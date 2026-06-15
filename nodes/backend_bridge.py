"""Bridge to an in-process native ZONOS2 backend.

The supported native backend is the MIT-licensed Saganaki22/Zonos2_TTS-ComfyUI
implementation. We load it lazily from either:
- this package's backend/Zonos2_TTS-ComfyUI folder, installed by install.py;
- a sibling ComfyUI/custom_nodes/Zonos2_TTS-ComfyUI checkout;
- the path pointed to by ZONOS2_NATIVE_BACKEND_PATH.

This avoids vendoring heavy model code while keeping a native, server-free runtime.
"""
from __future__ import annotations

import importlib
import importlib.util
import os
import platform
import sys
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType
from typing import Any, Callable

_BACKEND_PACKAGE_NAME = "_zonos2_native_backend"
_BACKEND_ROOT: Path | None = None
_BACKEND_LOADED = False


@dataclass(frozen=True)
class BackendStatus:
    available: bool
    root: str | None
    message: str
    version: str | None = None


class BackendUnavailable(RuntimeError):
    pass


def _flash_attention_importable() -> bool:
    try:
        from flash_attn import flash_attn_func  # noqa: F401
        return flash_attn_func is not None
    except Exception:
        return False


def effective_attention_backend(requested: str) -> tuple[str, str]:
    """Return backend attention name and a human-readable reason.

    The native backend may call flash_attn_func directly. On Windows portable
    ComfyUI installs this function is commonly unavailable, so we prefer
    PyTorch SDPA. PyTorch exposes scaled_dot_product_attention as a built-in
    attention implementation, which avoids the optional flash-attn package.
    """
    requested_norm = str(requested or "auto").strip().lower()
    if requested_norm in {"sdpa", "torch_sdpa", "scaled_dot_product_attention"}:
        return "SDPA", "SDPA requested"
    if requested_norm in {"flash_attention", "flash-attention", "flash"}:
        if _flash_attention_importable():
            return "flash_attention", "FlashAttention requested and available"
        return "SDPA", "FlashAttention requested but not importable; using PyTorch SDPA"
    if platform.system().lower() == "windows":
        return "SDPA", "auto on Windows; using PyTorch SDPA for portable ComfyUI stability"
    if _flash_attention_importable():
        return "flash_attention", "auto selected FlashAttention"
    return "SDPA", "auto selected PyTorch SDPA because FlashAttention is not importable"


def _install_sdpa_flash_fallback(native: ModuleType) -> None:
    """Patch missing flash_attn_func with a layout-compatible SDPA shim.

    Some versions of the native backend route through an internal `_flash`
    method and call the module global `flash_attn_func` directly. If
    flash-attn is not installed, that global is None and generation crashes
    with: TypeError: 'NoneType' object is not callable.

    flash-attn uses q/k/v layout [batch, seq, heads, dim]. PyTorch SDPA expects
    [batch, heads, seq, dim], so the shim transposes before and after the call.
    """
    if getattr(native, "flash_attn_func", None) is not None:
        return

    def _sdpa_flash_compatible(q, k, v, dropout_p=0.0, causal=False, **_kwargs):
        import torch.nn.functional as F

        q_sdpa = q.transpose(1, 2)
        k_sdpa = k.transpose(1, 2)
        v_sdpa = v.transpose(1, 2)
        out = F.scaled_dot_product_attention(
            q_sdpa,
            k_sdpa,
            v_sdpa,
            dropout_p=float(dropout_p or 0.0),
            is_causal=bool(causal),
        )
        return out.transpose(1, 2)

    native.flash_attn_func = _sdpa_flash_compatible
    native._zonos2_tts_sdpa_flash_fallback = True


def package_root() -> Path:
    return Path(__file__).resolve().parents[1]


def comfy_custom_nodes_root() -> Path:
    return package_root().parents[0]


def candidate_backend_roots() -> list[Path]:
    candidates: list[Path] = []
    env_path = os.environ.get("ZONOS2_NATIVE_BACKEND_PATH")
    if env_path:
        candidates.append(Path(env_path).expanduser())
    candidates.extend(
        [
            package_root() / "backend" / "Zonos2_TTS-ComfyUI",
            comfy_custom_nodes_root() / "Zonos2_TTS-ComfyUI",
            comfy_custom_nodes_root() / "Zonos2_TTS_ComfyUI",
            comfy_custom_nodes_root() / "Zonos2-TTS-ComfyUI",
            comfy_custom_nodes_root() / "Zonos2_TTS-ComfyUI-main",
        ]
    )
    unique: list[Path] = []
    seen: set[str] = set()
    for path in candidates:
        try:
            key = str(path.resolve())
        except Exception:
            key = str(path)
        if key not in seen:
            unique.append(path)
            seen.add(key)
    return unique


def _is_backend_root(path: Path) -> bool:
    return (path / "__init__.py").is_file() and (path / "loader.py").is_file() and (path / "runtime.py").is_file()


def find_backend_root() -> Path | None:
    for root in candidate_backend_roots():
        if _is_backend_root(root):
            return root
    return None


def _load_package(root: Path) -> ModuleType:
    global _BACKEND_LOADED, _BACKEND_ROOT
    if _BACKEND_LOADED and _BACKEND_ROOT == root and _BACKEND_PACKAGE_NAME in sys.modules:
        return sys.modules[_BACKEND_PACKAGE_NAME]

    spec = importlib.util.spec_from_file_location(
        _BACKEND_PACKAGE_NAME,
        root / "__init__.py",
        submodule_search_locations=[str(root)],
    )
    if spec is None or spec.loader is None:
        raise BackendUnavailable(f"Could not create import spec for native backend at {root}")

    module = importlib.util.module_from_spec(spec)
    sys.modules[_BACKEND_PACKAGE_NAME] = module
    spec.loader.exec_module(module)
    _BACKEND_LOADED = True
    _BACKEND_ROOT = root
    return module


def ensure_backend() -> ModuleType:
    root = find_backend_root()
    if root is None:
        tried = "\n".join(f"- {p}" for p in candidate_backend_roots())
        package = package_root()
        raise BackendUnavailable(
            "Native ZONOS2 backend not found. The wrapper is installed, but the "
            "Saganaki22/Zonos2_TTS-ComfyUI backend folder is missing.\n\n"
            "Fix options:\n"
            "- In ComfyUI: run the Zonos2 TTS Setup node with action = Install/update backend + dependencies, then restart ComfyUI.\n"
            "- Or while ComfyUI is stopped, run: " + str(package / "install_backend_windows.bat") + "\n"
            "- Or: python " + str(package / "install.py") + " --backend native\n\n"
            "Alternative: clone https://github.com/Saganaki22/Zonos2_TTS-ComfyUI "
            "next to this node, or set ZONOS2_NATIVE_BACKEND_PATH.\n\n"
            "Checked:\n" + tried
        )
    return _load_package(root)


def backend_status() -> BackendStatus:
    root = find_backend_root()
    if root is None:
        return BackendStatus(False, None, "Native backend not installed")
    try:
        module = _load_package(root)
        version = getattr(module, "__version__", None)
        return BackendStatus(True, str(root), "Native backend available", version)
    except Exception as exc:
        return BackendStatus(False, str(root), f"Native backend import failed: {exc}")


def import_backend_module(name: str) -> ModuleType:
    ensure_backend()
    module = importlib.import_module(f"{_BACKEND_PACKAGE_NAME}.{name}")
    if name == "native":
        _install_sdpa_flash_fallback(module)
    return module


def get_model_choices() -> list[str]:
    try:
        loader = import_backend_module("loader")
        return list(loader.get_model_choices())
    except Exception:
        return [
            "ZONOS2 BF16 - drbaph/ZONOS2-BF16",
            "ZONOS2 FP8 Mixed - drbaph/ZONOS2-FP8",
        ]


def load_model_bundle(model: str, dtype: str, attention: str, download_if_missing: bool, progress_callback: Callable[[int, int], None] | None = None) -> Any:
    loader = import_backend_module("loader")
    effective_attention, reason = effective_attention_backend(attention)
    bundle = loader.load_zonos2_bundle(
        model_choice=model,
        dtype_name=dtype,
        attention=effective_attention,
        download_if_missing=bool(download_if_missing),
        progress_callback=progress_callback,
    )
    try:
        setattr(bundle, "requested_attention", attention)
        setattr(bundle, "effective_attention", effective_attention)
        setattr(bundle, "attention_reason", reason)
    except Exception:
        pass
    return bundle


def unload_active_bundle() -> None:
    try:
        loader = import_backend_module("loader")
        loader.unload_active_bundle()
    except Exception:
        return


def sampling_options(**kwargs: Any) -> Any:
    native = import_backend_module("native")
    return native.SamplingOptions(**kwargs)


def generate_audio(bundle: Any, **kwargs: Any) -> dict:
    # Ensure the native module is patched before runtime calls its functions.
    import_backend_module("native")
    runtime = import_backend_module("runtime")
    return runtime.generate_zonos2_audio(bundle, **kwargs)
