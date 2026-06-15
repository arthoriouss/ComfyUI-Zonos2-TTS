# Troubleshooting

## Backend not installed

Run:

```bash
python install.py --backend native
```

Or clone `Saganaki22/Zonos2_TTS-ComfyUI` next to this nodepack in `custom_nodes`.

## CUDA out of memory

Try the FP8 mixed model, unload other ComfyUI models, reduce `max_new_tokens`, or restart ComfyUI after a failed generation.

## Voice clone is weak

Use 5–30 seconds of clear, single-speaker reference audio. Leave `clean_speaker_background` disabled unless the recording is truly studio-clean.

## Backend import failed

Open `Zonos2 TTS Diagnostics` and check the backend search paths and missing dependencies.
