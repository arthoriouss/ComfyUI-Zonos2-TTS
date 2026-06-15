# GitHub setup

```bash
git init
git add .
git commit -m "Initial release"
git branch -M main
git remote add origin https://github.com/arthoriouss/ComfyUI-Zonos2-TTS.git
git push -u origin main
```

To create a release archive automatically:

```bash
git tag v1.0.0
git push origin v1.0.0
```
