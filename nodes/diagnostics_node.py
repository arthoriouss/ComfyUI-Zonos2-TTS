from __future__ import annotations

import importlib.util
import platform
import sys
from pathlib import Path

from .backend_bridge import backend_status, candidate_backend_roots, comfy_custom_nodes_root, package_root
from .constants import CATEGORY


def _version(module: str) -> str:
    try:
        from importlib.metadata import version
        return version(module)
    except Exception:
        return "not installed"


class Zonos2TTSDiagnostics:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"include_paths": ("BOOLEAN", {"default": True})}}

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("report",)
    FUNCTION = "diagnose"
    CATEGORY = CATEGORY
    DESCRIPTION = "Report native backend, Python, CUDA and dependency status."

    def diagnose(self, include_paths: bool):
        status = backend_status()
        lines = [
            "Zonos2 TTS diagnostics",
            f"Python: {sys.version.split()[0]}",
            f"Platform: {platform.platform()}",
            f"Backend available: {status.available}",
            f"Backend root: {status.root or 'not found'}",
            f"Backend version: {status.version or 'unknown'}",
            f"Backend message: {status.message}",
            f"torch: {_version('torch')}",
            f"torchaudio: {_version('torchaudio')}",
            f"transformers: {_version('transformers')}",
            f"safetensors: {_version('safetensors')}",
            f"huggingface_hub: {_version('huggingface-hub')}",
        ]
        try:
            import torch
            lines.append(f"CUDA available: {torch.cuda.is_available()}")
            if torch.cuda.is_available():
                lines.append(f"CUDA device: {torch.cuda.get_device_name(0)}")
        except Exception as exc:
            lines.append(f"CUDA check failed: {exc}")
        if include_paths:
            lines.extend([
                "",
                f"Package root: {package_root()}",
                f"Comfy custom_nodes root: {comfy_custom_nodes_root()}",
                "Backend search paths:",
            ])
            lines.extend(f"- {path} {'[exists]' if path.exists() else ''}" for path in candidate_backend_roots())
        return ("\n".join(lines),)


class Zonos2TTSStartupStatus:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {}}

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("status",)
    FUNCTION = "status"
    CATEGORY = CATEGORY
    DESCRIPTION = "Small status node that works even before the native backend is installed."

    def status(self):
        status = backend_status()
        if status.available:
            return (f"Ready: {status.message}\nBackend root: {status.root}",)
        return (
            "Backend missing: the ComfyUI wrapper is installed, but the native "
            "ZONOS2 backend was not found.\n\n"
            "Fix: run the Zonos2 TTS Setup node with action = Install/update backend + dependencies, "
            "or stop ComfyUI and run install_backend_windows.bat. Restart ComfyUI after installation.",
        )
