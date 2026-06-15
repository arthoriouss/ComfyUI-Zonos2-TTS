# Third-party notices

This project integrates with, but does not bundle by default, the following projects and models:

| Component | Purpose | License / source |
|---|---|---|
| Zyphra/ZONOS2 | Original text-to-speech model and reference implementation | Apache-2.0 model card / upstream repository |
| Saganaki22/Zonos2_TTS-ComfyUI | Optional native in-process ComfyUI backend installed by `install.py` | MIT |
| drbaph/ZONOS2-BF16 and drbaph/ZONOS2-FP8 | ComfyUI-ready checkpoint packages used by the native backend | Check the model cards before use |
| Descript DAC 44.1 kHz | Audio codec assets used by the backend | Check upstream model/license |
| Hugging Face Hub | Model download/cache | Apache-2.0 |
| safetensors | Safe tensor loading | Apache-2.0 |

No model weights are included in this repository.
