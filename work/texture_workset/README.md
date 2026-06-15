# Texture Workset

This directory is generated from `planning/Nvidia_Build.xlsx` and the 16x PBR source pack.

Per texture folder:
- `source_16/` - copied source pack files.
- `upscaled_1024/` - nearest-neighbor 1024 working imports for Substance Designer.
- `substance/` - Substance Designer files and graph notes.
- `export/` - approved per-texture exports before resource-pack assembly.

Do not edit `source_16/` files directly. Use `upscaled_1024/` as Substance inputs and put authored outputs in `export/`.

Regenerate with:

```powershell
python tools\extract_texture_workset.py
python tools\upscale_workset.py --target-size 1024
```
