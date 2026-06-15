"""Node registry for ComfyUI Zonos2 TTS."""
from __future__ import annotations

from .clean_reference_node import Zonos2TTSCleanReferenceAudio
from .diagnostics_node import Zonos2TTSDiagnostics, Zonos2TTSStartupStatus
from .generate_node import Zonos2TTSGenerate, Zonos2TTSVoiceClone
from .memory_node import Zonos2TTSFreeMemory
from .model_node import Zonos2TTSModelLoader
from .setup_node import Zonos2TTSSetup

NODE_CLASS_MAPPINGS = {
    "Zonos2TTSSetup": Zonos2TTSSetup,
    "Zonos2TTSModelLoader": Zonos2TTSModelLoader,
    "Zonos2TTSGenerate": Zonos2TTSGenerate,
    "Zonos2TTSVoiceClone": Zonos2TTSVoiceClone,
    "Zonos2TTSCleanReferenceAudio": Zonos2TTSCleanReferenceAudio,
    "Zonos2TTSDiagnostics": Zonos2TTSDiagnostics,
    "Zonos2TTSFreeMemory": Zonos2TTSFreeMemory,
    "Zonos2TTSStartupStatus": Zonos2TTSStartupStatus,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "Zonos2TTSSetup": "Zonos2 TTS Setup",
    "Zonos2TTSModelLoader": "Zonos2 TTS Load Model",
    "Zonos2TTSGenerate": "Zonos2 TTS Generate",
    "Zonos2TTSVoiceClone": "Zonos2 TTS Voice Clone",
    "Zonos2TTSCleanReferenceAudio": "Zonos2 TTS Clean Reference Audio",
    "Zonos2TTSDiagnostics": "Zonos2 TTS Diagnostics",
    "Zonos2TTSFreeMemory": "Zonos2 TTS Free Memory",
    "Zonos2TTSStartupStatus": "Zonos2 TTS Startup Status",
}
