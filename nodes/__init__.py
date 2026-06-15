"""Node registry for ComfyUI Zonos2 TTS.

The registry keeps imports tolerant so lightweight CI jobs can import helper
modules without installing the full ComfyUI/Torch stack. In a real ComfyUI
runtime, Torch is already available and every node is registered normally.
"""
from __future__ import annotations

from importlib import import_module
from typing import Any

NODE_CLASS_MAPPINGS: dict[str, Any] = {}
NODE_DISPLAY_NAME_MAPPINGS: dict[str, str] = {}
_IMPORT_ERRORS: dict[str, str] = {}


def _register(module_name: str, class_name: str, key: str, display_name: str) -> None:
    try:
        module = import_module(f".{module_name}", __name__)
        cls = getattr(module, class_name)
    except Exception as exc:  # pragma: no cover - keeps no-Torch CI imports light
        _IMPORT_ERRORS[key] = f"{type(exc).__name__}: {exc}"
        return
    NODE_CLASS_MAPPINGS[key] = cls
    NODE_DISPLAY_NAME_MAPPINGS[key] = display_name


_register("setup_node", "Zonos2TTSSetup", "Zonos2TTSSetup", "Zonos2 TTS Setup")
_register("model_node", "Zonos2TTSModelLoader", "Zonos2TTSModelLoader", "Zonos2 TTS Load Model")
_register("generate_node", "Zonos2TTSGenerate", "Zonos2TTSGenerate", "Zonos2 TTS Generate")
_register("generate_node", "Zonos2TTSVoiceClone", "Zonos2TTSVoiceClone", "Zonos2 TTS Voice Clone")
_register("clean_reference_node", "Zonos2TTSCleanReferenceAudio", "Zonos2TTSCleanReferenceAudio", "Zonos2 TTS Clean Reference Audio")
_register("diagnostics_node", "Zonos2TTSDiagnostics", "Zonos2TTSDiagnostics", "Zonos2 TTS Diagnostics")
_register("memory_node", "Zonos2TTSFreeMemory", "Zonos2TTSFreeMemory", "Zonos2 TTS Free Memory")
_register("diagnostics_node", "Zonos2TTSStartupStatus", "Zonos2TTSStartupStatus", "Zonos2 TTS Startup Status")

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS"]
