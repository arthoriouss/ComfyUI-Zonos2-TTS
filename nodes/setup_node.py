from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

from .backend_bridge import backend_status, candidate_backend_roots, comfy_custom_nodes_root, package_root
from .constants import CATEGORY

ACTIONS = [
    "Check installation",
    "Install/update native backend",
    "Install lightweight dependencies",
    "Install/update backend + dependencies",
]


def _import_installer():
    installer_path = package_root() / "install.py"
    spec = importlib.util.spec_from_file_location("zonos2_tts_installer", installer_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load installer from {installer_path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["zonos2_tts_installer"] = module
    spec.loader.exec_module(module)
    return module


def _zonos_model_root() -> Path:
    return comfy_custom_nodes_root().parent / "models" / "zonos2"


def _folder_state(path: Path) -> str:
    if not path.exists():
        return "missing"
    if path.is_dir():
        try:
            count = sum(1 for _ in path.iterdir())
        except Exception:
            count = -1
        return f"present ({count} item(s))" if count >= 0 else "present"
    return "present but not a directory"


class Zonos2TTSSetup:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "action": (ACTIONS, {"default": "Check installation"}),
                "backend_ref": (
                    "STRING",
                    {
                        "default": "",
                        "multiline": False,
                        "tooltip": "Optional branch/tag for Saganaki22/Zonos2_TTS-ComfyUI. Leave empty for the default branch.",
                    },
                ),
                "include_paths": ("BOOLEAN", {"default": True}),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("report",)
    FUNCTION = "run"
    CATEGORY = CATEGORY
    DESCRIPTION = "One-click setup/check node for the native ZONOS2 backend and lightweight dependencies."

    def run(self, action: str, backend_ref: str, include_paths: bool):
        lines: list[str] = ["Zonos2 TTS setup", f"Action: {action}"]
        restart_recommended = False

        if action in {"Install lightweight dependencies", "Install/update backend + dependencies"}:
            try:
                installer = _import_installer()
                code = int(installer.install_lightweight_dependencies())
                lines.append(f"Lightweight dependency install exit code: {code}")
                if code != 0:
                    lines.append("Dependency installation failed. See the ComfyUI console for the pip output.")
            except Exception as exc:
                lines.append(f"Dependency installation failed: {exc}")

        if action in {"Install/update native backend", "Install/update backend + dependencies"}:
            try:
                installer = _import_installer()
                code = int(installer.install_native_backend(str(backend_ref or "").strip()))
                lines.append(f"Native backend install exit code: {code}")
                if code == 0:
                    restart_recommended = True
                    lines.append("Native backend installed or already present.")
                else:
                    lines.append("Native backend installation failed. See the ComfyUI console for Git/pip output.")
            except Exception as exc:
                lines.append(f"Native backend installation failed: {exc}")

        status = backend_status()
        lines.extend(
            [
                "",
                "Current status",
                f"Backend available: {status.available}",
                f"Backend root: {status.root or 'not found'}",
                f"Backend message: {status.message}",
                f"Backend version: {status.version or 'unknown'}",
                f"ZONOS2 model folder: {_zonos_model_root()}",
                f"ZONOS2 model folder state: {_folder_state(_zonos_model_root())}",
            ]
        )

        if include_paths:
            lines.extend(["", "Backend search paths:"])
            for path in candidate_backend_roots():
                lines.append(f"- {path} [{_folder_state(path)}]")

        if restart_recommended:
            lines.extend(
                [
                    "",
                    "Restart recommended:",
                    "Stop ComfyUI completely, then start it again so Python imports the newly installed backend cleanly.",
                ]
            )
        elif not status.available:
            lines.extend(
                [
                    "",
                    "Next step:",
                    "Run this node with action = Install/update backend + dependencies, or run install_backend_windows.bat while ComfyUI is stopped.",
                ]
            )

        return ("\n".join(lines),)
