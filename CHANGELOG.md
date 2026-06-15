# Changelog

## 1.2.1

- Keep runtime behavior unchanged.
- Fix lightweight GitHub Actions tests on Python 3.10/3.11/3.12 when Torch is not installed.
- Make `nodes/__init__.py` tolerant to optional runtime-only dependency imports.
- Improve README and README_FR with clearer setup, backend, preset, and CI documentation.

## 1.2.0

- Added `conditioning_preset` to `Zonos2 TTS Generate` and `Zonos2 TTS Voice Clone`.
- Renamed advanced acoustic bucket labels to clearer human-readable ranges.
- Kept bucket-based controls instead of free numeric floats because the native backend expects bucket indices.
- Preserved manual advanced mode for users who want direct bucket control.


## 1.1.0

- Added `Zonos2 TTS Setup` for in-ComfyUI backend/dependency checks and backend installation.
- Setup node reports backend status, searched paths, model-folder state, and restart guidance.
- Missing-backend messages now point users to the Setup node first, with scripts as fallback.
- No inference behavior change.

## 1.0.2

- Added a dedicated `install_backend_windows.bat` helper.
- Improved the missing-backend error with exact recovery commands.
- Improved Startup Status guidance when the native backend is not installed.
- No inference behavior change.

## 1.0.1

- Fix Windows portable ComfyUI crash when the native backend attempts to call missing `flash_attn_func`.
- Auto-select PyTorch SDPA on Windows or whenever `flash-attn` is not importable.
- Add a layout-compatible SDPA shim for native backend versions that call `flash_attn_func` directly.
- Improve loader status with requested/effective attention backend details.

## 1.0.0

- Initial GitHub-ready native in-process ZONOS2 wrapper.
- Native backend installer for Saganaki22/Zonos2_TTS-ComfyUI.
- Zonos2 TTS model loader, generation, voice clone, reference cleanup, diagnostics, and free-memory nodes.
- No-server workflow while keeping an install-time separation from heavy backend code and model weights.
