from __future__ import annotations

from .audio_utils import clean_reference_dsp
from .constants import CATEGORY


class Zonos2TTSCleanReferenceAudio:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "audio": ("AUDIO", {"tooltip": "Reference audio to prepare before ZONOS2 voice cloning."}),
                "strength": ("FLOAT", {"default": 0.35, "min": 0.0, "max": 1.0, "step": 0.01, "tooltip": "Wet/dry mix for conservative DSP cleanup. Lower values preserve speaker timbre."}),
                "trim_silence": ("BOOLEAN", {"default": True}),
                "normalize": ("BOOLEAN", {"default": True}),
                "highpass_hz": ("FLOAT", {"default": 50.0, "min": 0.0, "max": 180.0, "step": 1.0}),
                "target_dbfs": ("FLOAT", {"default": -23.0, "min": -36.0, "max": -12.0, "step": 0.5}),
            }
        }

    RETURN_TYPES = ("AUDIO", "AUDIO", "STRING")
    RETURN_NAMES = ("clean_audio", "removed_noise", "report")
    FUNCTION = "clean"
    CATEGORY = CATEGORY
    DESCRIPTION = "Conservative reference-audio cleanup for voice cloning."

    def clean(self, audio: dict, strength: float, trim_silence: bool, normalize: bool, highpass_hz: float, target_dbfs: float):
        return clean_reference_dsp(audio, strength, bool(trim_silence), bool(normalize), highpass_hz, target_dbfs)
