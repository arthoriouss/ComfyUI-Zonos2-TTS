from __future__ import annotations

import gc

from .backend_bridge import unload_active_bundle
from .constants import CATEGORY


class Zonos2TTSFreeMemory:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"clear_cuda_cache": ("BOOLEAN", {"default": True})}}

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("status",)
    FUNCTION = "free"
    CATEGORY = CATEGORY
    DESCRIPTION = "Unload the active ZONOS2 TTS bundle and free accelerator cache where possible."

    def free(self, clear_cuda_cache: bool):
        unload_active_bundle()
        gc.collect()
        if clear_cuda_cache:
            try:
                import torch
                if torch.cuda.is_available():
                    torch.cuda.empty_cache()
            except Exception:
                pass
        return ("ZONOS2 TTS bundle unloaded.",)
