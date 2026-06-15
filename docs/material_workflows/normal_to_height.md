# Minecraft Height From Normal Workflow

## Why The Source Normals Look Wrong In Substance

The source pack declares `format=lab-pbr/1.3` in `assets/minecraft/optifine/texture.properties`, so its Java `_n` textures should be treated as LabPBR, not as generic Substance tangent-space normal maps.

Verified ecosystem conventions:
- Iris/OptiFine-style Java shader packs load normal and specular atlas variants with `_n` and `_s` suffixes.
- Iris documents two common formats: LabPBR and oldPBR/seusPBR.
- LabPBR `_n`: red stores normal X, green stores normal Y in DirectX/Y- top-down convention, blue stores material AO, and alpha stores height/displacement for parallax.
- LabPBR reconstructs normal Z from red/green, so importing RGB into Substance as a normal is wrong because the blue channel is AO, not Z.
- LabPBR `_s`: red is perceptual smoothness, green is F0/metal selection, blue is porosity or subsurface scattering, and alpha is emissive.
- oldPBR/seusPBR convention: `_n` RGB is the normal and `_n` alpha is height; `_s` red is smoothness, green is metalness, and blue is emissiveness.
- Adobe's current Substance docs describe OpenGL and DirectX normal formats as differing by the green/Y channel; DirectX is Y- and OpenGL is Y+.

Useful references:
- `https://shaders.properties/current/how-to/pbr_standards/`
- `https://shaderlabs.org/wiki/LabPBR_Material_Standard`
- `https://optifine.readthedocs.io/shaders_dev/textures.html`
- `https://experienceleague.adobe.com/en/docs/substance-3d/bakers/common-questions/what-is-the-difference-between-the-opengl-and-directx-normal-format`

## Project Interpretation

For this project, the height map that best matches Minecraft shader behavior is the `_n` alpha channel. The red/green normal channels affect lighting direction; they do not define one unique displayed height. A reconstructed height from normal XY is only an approximation and can disagree with the actual shader parallax height.

Use the extracted alpha height as the in-game height/parallax source. Do not normalize it if the goal is exact Minecraft parity. For 16x16 block textures, nearest-neighbor upscaling preserves every original source pixel as a 64x64 cell at 1024.

## Script

Use:

```powershell
python tools\normal_to_height_workset.py --limit oak_planks
python tools\normal_to_height_workset.py --overwrite
```

Important options:
- `--target-size 1024`: nearest-neighbor upscale size for generated height.
- `--green-invert auto|true|false`: auto uses LabPBR DirectX/Y- without flipping; use `true` for OpenGL/Y+ inputs or diagnosis.
- `--format auto|labpbr|oldpbr`: auto checks the pack's `texture.properties` and currently resolves to LabPBR.
- `--height-source minecraft`: default; extracts exact `_n` alpha height.
- `--height-source integrated-normal`: optional diagnostic; reconstructs approximate height from normal XY.
- `--source source_16`: source folder under each texture workset folder.
- `--limit <texture_folder>`: process one exact texture folder.
- `--dry-run`: write only the report.
- `--overwrite`: replace generated outputs.

Output pattern:
- `work/texture_workset/<texture>/source_16/<relative_path>/<name>_height.png`
- `work/texture_workset/<texture>/upscaled_1024/<relative_path>/<name>_height.png`
- `work/texture_workset/_normal_to_height_1024.csv`

## Algorithm

The script:
1. Scans `work/texture_workset/*/source_16/**/*_n.png`.
2. Processes any normal-map dimensions, including 16x16 blocks, 32x/64x entity maps, and animated water atlases.
3. Extracts `_n` alpha directly as an 8-bit grayscale height map.
4. Writes the original-size height beside the normal in `source_16`.
5. Writes a nearest-neighbor upscaled height beside the normal in `upscaled_1024`, preserving the source aspect ratio.
6. Reports dimensions, output paths, alpha range, skipped folders, and warnings in the CSV.

The optional `--height-source integrated-normal` mode:
1. Decodes LabPBR red/green as normal XY and reconstructs Z with `sqrt(1 - x*x - y*y)`.
2. Treats LabPBR blue as AO, not normal Z.
3. Converts normal XY to gradients and integrates them with least squares.
4. Produces an approximate authoring guide, not exact in-game height.

## Substance Use

In Substance Designer:
- Import the generated `upscaled_1024/*_height.png` as a grayscale bitmap.
- Keep it as a block/pixel guide; avoid blurring it unless making a very small bevel or softened seam mask.
- Use it as the source-pack Minecraft height/parallax reference alongside base-color seam extraction and procedural 16x16 masks.
- Generate final normals from the combined Substance height instead of importing the source LabPBR `_n` as a conventional normal.
- If comparing to the source `_n`, remember that LabPBR green is DirectX/Y- and blue is AO.
