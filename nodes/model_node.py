from __future__ import annotations

from .backend_bridge import get_model_choices, load_model_bundle
from .constants import CATEGORY, MODEL_TYPE

try:
    from comfy.utils import ProgressBar
except Exception:  # pragma: no cover
    ProgressBar = None


def _progress_callback(total: int | None = None):
    pbar = ProgressBar(total) if ProgressBar is not None and total else None

    def update(current: int, reported_total: int) -> None:
        nonlocal pbar
        if pbar is None and ProgressBar is not None:
            pbar = ProgressBar(reported_total)
        if pbar is not None:
            pbar.update_absolute(current, reported_total)

    return update


class Zonos2TTSModelLoader:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "model": (
                    get_model_choices(),
                    {
                        "tooltip": "ZONOS2 checkpoint in ComfyUI/models/zonos2. The default BF16/FP8 presets use the native in-process backend assets.",
                    },
                ),
                "dtype": (
                    ["auto", "bf16", "fp16"],
                    {"default": "auto", "tooltip": "Runtime dtype. FP8 mixed checkpoints require auto or bf16."},
                ),
                "attention": (
                    ["auto", "SDPA", "flash_attention"],
                    {"default": "auto", "tooltip": "Auto uses FlashAttention when compatible, otherwise PyTorch SDPA."},
                ),
                "download_if_missing": (
                    "BOOLEAN",
                    {"default": True, "tooltip": "Download only missing model assets into ComfyUI/models/zonos2."},
                ),
            }
        }

    RETURN_TYPES = (MODEL_TYPE, "STRING")
    RETURN_NAMES = ("zonos2_model", "status")
    FUNCTION = "load_model"
    CATEGORY = CATEGORY
    DESCRIPTION = "Load ZONOS2 directly inside ComfyUI using the native in-process backend."

    def load_model(self, model: str, dtype: str, attention: str, download_if_missing: bool):
        bundle = load_model_bundle(
            model=model,
            dtype=dtype,
            attention=attention,
            download_if_missing=bool(download_if_missing),
            progress_callback=_progress_callback(),
        )
        status = (
            "Zonos2 TTS model loaded\n"
            f"Model: {model}\n"
            f"DType: {dtype}\n"
            f"Attention requested: {getattr(bundle, 'requested_attention', attention)}\n"
            f"Attention effective: {getattr(bundle, 'effective_attention', getattr(bundle, 'attention', attention))}\n"
            f"Attention note: {getattr(bundle, 'attention_reason', 'unknown')}\n"
            f"Device: {getattr(bundle, 'device', 'unknown')}\n"
            f"Quantization: {getattr(bundle, 'quantization', None) or 'none'}"
        )
        return (bundle, status)
