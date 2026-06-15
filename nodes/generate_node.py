from __future__ import annotations

from .backend_bridge import generate_audio, sampling_options
from .constants import CATEGORY, MODEL_TYPE

try:
    from comfy.utils import ProgressBar
except Exception:  # pragma: no cover
    ProgressBar = None

# ZONOS/ZONOS2 native conditioning is bucket-based for these acoustic controls.
# The labels below intentionally show the real bucket ranges, because the backend
# expects bucket indices, not arbitrary floating-point targets.
SPEAKING_RATE_OPTIONS = [
    "default — let backend infer",
    "0 — very slow / unusual (0–8)",
    "1 — slow (8–11)",
    "2 — relaxed (11–14)",
    "3 — natural conversation (14–17)",
    "4 — quick (17–21)",
    "5 — very quick (21–28)",
    "6 — extremely fast (28–40)",
    "7 — experimental / fastest (40+)",
]

QUALITY_BUCKET_LABELS = {
    "loudness_lufs": [
        "-1000 to -50", "-50 to -45.5", "-45.5 to -41", "-41 to -36.5",
        "-36.5 to -32", "-32 to -27.5", "-27.5 to -23", "-23 to -18.5",
        "-18.5 to -14", "-14 to -9.5", "-9.5 to -5", "-5+",
    ],
    "estimated_snr": [
        "-1000 to 0", "0 to 6", "6 to 12", "12 to 18", "18 to 24", "24 to 30",
        "30 to 36", "36 to 42", "42 to 48", "48 to 54", "54 to 60", "60+",
    ],
    "maximum_pause": [
        "0 to 0.5", "0.5 to 1", "1 to 1.5", "1.5 to 2", "2 to 2.5", "2.5 to 3",
        "3 to 3.5", "3.5 to 4", "4 to 4.5", "4.5 to 5", "5 to 5.5", "5.5 to 6",
    ],
    "estimated_bandlimit_hz": [
        "495 to 3433", "3433 to 6371", "6371 to 9310", "9310 to 12248",
        "12248 to 15186", "15186 to 18124", "18124 to 21062", "21062 to 24000",
    ],
    "leading_silence": ["0 to 0.05", "0.05 to 0.1", "0.1 to 0.25", "0.25 to 0.5", "0.5 to 1", "1 to 2", "2 to 4", "4+"],
    "trailing_silence": ["0 to 0.05", "0.05 to 0.1", "0.1 to 0.25", "0.25 to 0.5", "0.5 to 1", "1 to 2", "2 to 4", "4+"],
}

# Presets deliberately map to bucket IDs. They are conservative defaults, not a
# second hidden model. Choose "Manual advanced buckets" to use the controls below.
CONDITIONING_PRESETS: dict[str, dict[str, int | None]] = {
    "Manual advanced buckets": {},
    "Faithful clean clone — recommended": {
        "speaking_rate": 3,
        "loudness_lufs": 7,
        "estimated_snr": 6,
        "maximum_pause": 2,
        "estimated_bandlimit_hz": 5,
        "leading_silence": 1,
        "trailing_silence": 2,
    },
    "Stable clean output — fewer artifacts": {
        "speaking_rate": 3,
        "loudness_lufs": 6,
        "estimated_snr": 7,
        "maximum_pause": 1,
        "estimated_bandlimit_hz": 5,
        "leading_silence": 1,
        "trailing_silence": 2,
    },
    "Expressive natural voice": {
        "speaking_rate": 3,
        "loudness_lufs": 7,
        "estimated_snr": 5,
        "maximum_pause": 2,
        "estimated_bandlimit_hz": 5,
        "leading_silence": 2,
        "trailing_silence": 2,
    },
    "Narration slow and posed": {
        "speaking_rate": 2,
        "loudness_lufs": 6,
        "estimated_snr": 6,
        "maximum_pause": 3,
        "estimated_bandlimit_hz": 5,
        "leading_silence": 2,
        "trailing_silence": 3,
    },
    "Phone / compressed reference": {
        "speaking_rate": 3,
        "loudness_lufs": 7,
        "estimated_snr": 5,
        "maximum_pause": 2,
        "estimated_bandlimit_hz": 3,
        "leading_silence": 1,
        "trailing_silence": 2,
    },
}


def _bucket_options(control: str) -> list[str]:
    return ["default — let backend infer", *[f"{index} — {label}" for index, label in enumerate(QUALITY_BUCKET_LABELS[control])]]


def _bucket(value: str) -> int:
    if str(value).startswith("default"):
        return -1
    return int(str(value).split("—", 1)[0].split(":", 1)[0].strip())


def _quality_buckets(
    loudness_lufs: str,
    estimated_snr: str,
    maximum_pause: str,
    estimated_bandlimit_hz: str,
    leading_silence: str,
    trailing_silence: str,
) -> list[int | None]:
    values = [loudness_lufs, estimated_snr, maximum_pause, estimated_bandlimit_hz, leading_silence, trailing_silence]
    return [None if str(value).startswith("default") else _bucket(value) for value in values]


def _apply_conditioning_preset(
    preset_name: str,
    speaking_rate: str,
    loudness_lufs: str,
    estimated_snr: str,
    maximum_pause: str,
    estimated_bandlimit_hz: str,
    leading_silence: str,
    trailing_silence: str,
) -> tuple[int, list[int | None], str]:
    preset = CONDITIONING_PRESETS.get(str(preset_name), {})
    if preset:
        speaking_rate_bucket = int(preset["speaking_rate"])
        quality = [
            preset["loudness_lufs"],
            preset["estimated_snr"],
            preset["maximum_pause"],
            preset["estimated_bandlimit_hz"],
            preset["leading_silence"],
            preset["trailing_silence"],
        ]
        return speaking_rate_bucket, [int(v) if v is not None else None for v in quality], "preset"

    return (
        _bucket(speaking_rate),
        _quality_buckets(loudness_lufs, estimated_snr, maximum_pause, estimated_bandlimit_hz, leading_silence, trailing_silence),
        "manual",
    )


def _text_input(default: str = "Hello! This is ZONOS2 running natively inside ComfyUI."):
    return ("STRING", {"multiline": True, "default": default, "tooltip": "UTF-8 text to synthesize."})


def _controls() -> dict:
    return {
        "conditioning_preset": (
            list(CONDITIONING_PRESETS.keys()),
            {
                "default": "Manual advanced buckets",
                "tooltip": "Use a safe preset or choose Manual advanced buckets to use the bucket controls below. ZONOS2 conditioning is bucket-based, not free numeric conditioning.",
            },
        ),
        "max_new_tokens": ("INT", {"default": 1024, "min": 32, "max": 6000, "step": 8, "tooltip": "Maximum generated DAC-code frames. Higher allows longer speech and uses more memory/time."}),
        "temperature": ("FLOAT", {"default": 1.15, "min": 0.0, "max": 2.0, "step": 0.01, "tooltip": "Lower is more stable; higher is more expressive but riskier."}),
        "top_k": ("INT", {"default": 106, "min": 0, "max": 1026, "step": 1, "tooltip": "Sampling candidate count. Lower is more stable; higher is more varied."}),
        "top_p": ("FLOAT", {"default": 0.0, "min": 0.0, "max": 1.0, "step": 0.01, "tooltip": "Nucleus sampling. 0 disables it; ZONOS2 is usually tuned around top_k + min_p."}),
        "min_p": ("FLOAT", {"default": 0.18, "min": 0.0, "max": 1.0, "step": 0.01, "tooltip": "Probability floor relative to the best candidate. Higher is stricter."}),
        "repetition_window": ("INT", {"default": 50, "min": 0, "max": 512, "step": 1}),
        "repetition_penalty": ("FLOAT", {"default": 1.2, "min": 1.0, "max": 2.0, "step": 0.01}),
        "repetition_codebooks": ("INT", {"default": 8, "min": -1, "max": 9, "step": 1}),
        "speaking_rate": (SPEAKING_RATE_OPTIONS, {"default": "default — let backend infer", "tooltip": "Bucketed speaking speed. Use Manual advanced buckets preset to make this value active."}),
        "loudness_lufs": (_bucket_options("loudness_lufs"), {"default": "default — let backend infer", "tooltip": "Bucketed perceived loudness target. Not an exact LUFS meter value."}),
        "estimated_snr": (_bucket_options("estimated_snr"), {"default": "default — let backend infer", "tooltip": "Bucketed signal-to-noise target. Higher usually means cleaner output."}),
        "maximum_pause": (_bucket_options("maximum_pause"), {"default": "default — let backend infer", "tooltip": "Bucketed maximum pause duration. Lower = more continuous; higher = more spaced/narrative."}),
        "estimated_bandlimit_hz": (_bucket_options("estimated_bandlimit_hz"), {"default": "default — let backend infer", "tooltip": "Bucketed audio bandwidth. Lower sounds phone/compressed; higher sounds wider/cleaner."}),
        "leading_silence": (_bucket_options("leading_silence"), {"default": "default — let backend infer", "tooltip": "Bucketed silence at the start."}),
        "trailing_silence": (_bucket_options("trailing_silence"), {"default": "3 — 0.25 to 0.5", "tooltip": "Bucketed silence at the end."}),
        "seed": ("INT", {"default": 0, "min": 0, "max": 2**63 - 1}),
    }


def _options(max_new_tokens: int, temperature: float, top_k: int, top_p: float, min_p: float, repetition_window: int, repetition_penalty: float, repetition_codebooks: int, seed: int):
    return sampling_options(
        max_new_tokens=int(max_new_tokens),
        temperature=float(temperature),
        top_k=int(top_k),
        top_p=float(top_p),
        min_p=float(min_p),
        repetition_window=int(repetition_window),
        repetition_penalty=float(repetition_penalty),
        repetition_codebooks=int(repetition_codebooks),
        seed=int(seed),
    )


def _progress(total: int | None = None):
    pbar = ProgressBar(total) if ProgressBar is not None and total else None

    def update(current: int, reported_total: int) -> None:
        nonlocal pbar
        if pbar is None and ProgressBar is not None:
            pbar = ProgressBar(reported_total)
        if pbar is not None:
            pbar.update_absolute(current, reported_total)

    return update


class Zonos2TTSGenerate:
    @classmethod
    def INPUT_TYPES(cls):
        required = {"zonos2_model": (MODEL_TYPE,), "text": _text_input()}
        required.update(_controls())
        return {"required": required}

    RETURN_TYPES = ("AUDIO",)
    RETURN_NAMES = ("audio",)
    FUNCTION = "generate"
    CATEGORY = CATEGORY
    DESCRIPTION = "Generate speech with the native ZONOS2 TTS backend."

    def generate(self, zonos2_model, text: str, conditioning_preset: str, max_new_tokens: int, temperature: float, top_k: int, top_p: float, min_p: float, repetition_window: int, repetition_penalty: float, repetition_codebooks: int, speaking_rate: str, loudness_lufs: str, estimated_snr: str, maximum_pause: str, estimated_bandlimit_hz: str, leading_silence: str, trailing_silence: str, seed: int):
        opts = _options(max_new_tokens, temperature, top_k, top_p, min_p, repetition_window, repetition_penalty, repetition_codebooks, seed)
        speaking_rate_bucket, quality_buckets, _mode = _apply_conditioning_preset(
            conditioning_preset, speaking_rate, loudness_lufs, estimated_snr, maximum_pause, estimated_bandlimit_hz, leading_silence, trailing_silence
        )
        audio = generate_audio(
            zonos2_model,
            text=text,
            options=opts,
            speaking_rate_bucket=speaking_rate_bucket,
            quality_buckets=quality_buckets,
            progress_callback=_progress(opts.max_new_tokens),
        )
        return (audio,)


class Zonos2TTSVoiceClone:
    @classmethod
    def INPUT_TYPES(cls):
        required = {
            "zonos2_model": (MODEL_TYPE,),
            "text": _text_input("Bonjour, ceci est un test de clonage vocal avec ZONOS2."),
            "reference_audio": ("AUDIO", {"tooltip": "5 to 30 seconds of clear single-speaker speech is recommended."}),
            "clean_speaker_background": ("BOOLEAN", {"default": False, "tooltip": "Enable only for genuinely clean studio-like reference audio."}),
            "accurate_mode": ("BOOLEAN", {"default": True, "tooltip": "Closer voice match when enabled; expressive mode when disabled."}),
        }
        required.update(_controls())
        return {"required": required}

    RETURN_TYPES = ("AUDIO",)
    RETURN_NAMES = ("audio",)
    FUNCTION = "clone"
    CATEGORY = CATEGORY
    DESCRIPTION = "Audio-only zero-shot voice cloning with ZONOS2; no transcript required."

    def clone(self, zonos2_model, text: str, reference_audio: dict, clean_speaker_background: bool, accurate_mode: bool, conditioning_preset: str, max_new_tokens: int, temperature: float, top_k: int, top_p: float, min_p: float, repetition_window: int, repetition_penalty: float, repetition_codebooks: int, speaking_rate: str, loudness_lufs: str, estimated_snr: str, maximum_pause: str, estimated_bandlimit_hz: str, leading_silence: str, trailing_silence: str, seed: int):
        opts = _options(max_new_tokens, temperature, top_k, top_p, min_p, repetition_window, repetition_penalty, repetition_codebooks, seed)
        speaking_rate_bucket, quality_buckets, _mode = _apply_conditioning_preset(
            conditioning_preset, speaking_rate, loudness_lufs, estimated_snr, maximum_pause, estimated_bandlimit_hz, leading_silence, trailing_silence
        )
        audio = generate_audio(
            zonos2_model,
            text=text,
            options=opts,
            speaking_rate_bucket=speaking_rate_bucket,
            quality_buckets=quality_buckets,
            reference_audio=reference_audio,
            clean_speaker_background=bool(clean_speaker_background),
            accurate_mode=bool(accurate_mode),
            progress_callback=_progress(opts.max_new_tokens),
        )
        return (audio,)
