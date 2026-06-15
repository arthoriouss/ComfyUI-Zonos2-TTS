# ComfyUI Zonos2 TTS

Server-free ComfyUI nodes for Zyphra/ZONOS2 text-to-speech and audio-only voice cloning.

This project keeps a clean ComfyUI UX while installing a separate native PyTorch backend for ZONOS2 inference.

> Use only voices you own or have explicit permission to clone. Disclose synthetic audio.

## How it works

This is not an HTTP server integration. The native backend is imported into the same Python process as ComfyUI.

```text
ComfyUI
  ↓ Python import
ComfyUI-Zonos2-TTS
  ↓ Python import
backend/Zonos2_TTS-ComfyUI
  ↓
ZONOS2 loaded into VRAM
```

The `backend/Zonos2_TTS-ComfyUI` folder contains the native PyTorch engine used by the nodes. It is installed separately by the `Zonos2 TTS Setup` node or by the provided scripts.

## Why this exists

The official ZONOS2 repository exposes both a server API and an offline Python API, but the official local environment is Linux/CUDA-oriented. This nodepack keeps a clean ComfyUI UX while relying on the community native backend for in-process ComfyUI execution.

## Nodes

- `Zonos2 TTS Setup`
- `Zonos2 TTS Load Model`
- `Zonos2 TTS Generate`
- `Zonos2 TTS Voice Clone`
- `Zonos2 TTS Clean Reference Audio`
- `Zonos2 TTS Diagnostics`
- `Zonos2 TTS Free Memory`
- `Zonos2 TTS Startup Status`

## Install

From `ComfyUI/custom_nodes`:

```bash
git clone https://github.com/arthoriouss/ComfyUI-Zonos2-TTS.git
```

Then either use the setup node inside ComfyUI or run the installer from the new folder.

### Option A — one-click inside ComfyUI

Add `Zonos2 TTS Setup`, set `action` to:

```text
Install/update backend + dependencies
```

Queue it once, then fully restart ComfyUI.

### Option B — Windows portable ComfyUI

From the `ComfyUI-Zonos2-TTS` folder:

```bat
install_portable_windows.bat
```

### Option C — Linux / venv

From the `ComfyUI-Zonos2-TTS` folder:

```bash
python install.py --backend native
```

The installer does not intentionally replace ComfyUI's `torch`, `torchaudio`, or `transformers`.

## Backend missing

If ComfyUI shows:

```text
Native ZONOS2 backend not found
```

add `Zonos2 TTS Setup`, run:

```text
Install/update backend + dependencies
```

then restart ComfyUI.

Windows alternative: stop ComfyUI and run:

```bat
install_backend_windows.bat
```

Both paths install the `Saganaki22/Zonos2_TTS-ComfyUI` backend into:

```text
backend/Zonos2_TTS-ComfyUI
```

without replacing ComfyUI's Torch/CUDA stack.

## Workflow: voice clone

```text
Load Audio
    ↓
Zonos2 TTS Clean Reference Audio
    ↓ clean_audio
Zonos2 TTS Voice Clone
    ↑ zonos2_model
Zonos2 TTS Load Model

Zonos2 TTS Voice Clone
    ↓ audio
Preview Audio
```

Reference audio tips:

- 5–30 seconds;
- one speaker;
- no music;
- minimal reverb;
- minimal background noise;
- use the same target language/accent when possible.

## Workflow: plain TTS

```text
Zonos2 TTS Load Model
    ↓ zonos2_model
Zonos2 TTS Generate
    ↓ audio
Preview Audio
```

`Zonos2 TTS Generate` runs without a voice reference. It does not perform voice cloning and does not select from a named voice library. For a precise and stable voice, use `Zonos2 TTS Voice Clone` with reference audio.

## Model notes

The native backend manages these assets under:

```text
ComfyUI/models/zonos2/
├── zonos2-bf16.safetensors
├── zonos2-fp8-mixed.safetensors
├── dac_44khz/
└── speaker_encoder/
```

Start with the FP8 mixed model if VRAM is tight. Use BF16 if you have enough VRAM.

## Voice conditioning controls

ZONOS2 uses **bucketed conditioning** for acoustic controls. Fields such as `speaking_rate`, `loudness_lufs`, `estimated_snr`, `maximum_pause`, `estimated_bandlimit_hz`, `leading_silence`, and `trailing_silence` intentionally expose ranges rather than arbitrary free numeric values.

Version 1.2.0 adds `conditioning_preset`:

- `Manual advanced buckets`: use the advanced bucket controls as-is.
- `Faithful clean clone — recommended`: clean faithful cloning.
- `Stable clean output — fewer artifacts`: safer and more stable output.
- `Expressive natural voice`: more lively prosody.
- `Narration slow and posed`: slower narration.
- `Phone / compressed reference`: better match for phone/compressed references.

When `conditioning_preset` is set to anything other than `Manual advanced buckets`, the advanced bucket fields are ignored. This is intentional: a preset should produce clear and reproducible behavior.

To manually control `speaking_rate`, `loudness_lufs`, `estimated_snr`, `maximum_pause`, `estimated_bandlimit_hz`, `leading_silence`, and `trailing_silence`, set:

```text
conditioning_preset = Manual advanced buckets
```

Keeping guided ranges is intentional: it matches the native backend, prevents invalid conditioning, and gives beginners safer controls while keeping manual buckets for advanced users.

Recommended starting point for voice cloning:

```text
conditioning_preset = Faithful clean clone — recommended
accurate_mode = true
temperature = 1.00 to 1.15
topk = 80 to 106
min_p = 0.18 to 0.20
top_p = 0.0
```

For a more expressive result:

```text
conditioning_preset = Expressive natural voice
accurate_mode = false
temperature = 1.10 to 1.25
topk = 106
min_p = 0.18
top_p = 0.0
```

## Attention backend note

On Windows portable ComfyUI, `auto` resolves to PyTorch SDPA. This avoids optional FlashAttention wheels and prevents crashes when the native backend attempts to call a missing `flash_attn_func`.

Use `flash_attention` only if your environment really has a working compatible FlashAttention install.

## Free memory

`Zonos2 TTS Free Memory` unloads ZONOS2 from VRAM/RAM after generation.

You can run it by itself when you are done with ZONOS2 and want to switch to another heavy workflow such as SDXL, Flux, video, or another TTS model.

## Publish to ComfyUI Registry

Before publishing to the ComfyUI Registry / ComfyUI Manager, edit `pyproject.toml`:

```toml
[tool.comfy]
PublisherId = "your-publisher-id"
DisplayName = "Zonos2 TTS"
```

The `PublisherId` must be created by the repository maintainer.

## License and credits

This project is a ComfyUI wrapper. It does not include ZONOS2 weights, personal voices, or audio files.

See:

- `LICENSE`
- `NOTICE.md`
- `THIRD_PARTY_NOTICES.md`
- `RESPONSIBLE_USE.md`
