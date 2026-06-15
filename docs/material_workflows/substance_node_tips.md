# Substance Designer Node Tips

## Tile Generator Grayscale: Random 16x16 Pixel Masks

Useful for preserving Minecraft's original 16x16 pixel logic while adding higher-resolution procedural detail.

Basic setup:
1. Add `Tile Generator Grayscale`.
2. Set it to a `16 x 16` grid.
3. Set the pattern to square tiles.
4. Set `Pattern > Pattern Specific` to `0` so there is no stroke/gap around each tile.
5. Set `Luminance Random` to `1` so each tile gets a random grayscale value.
6. Keep other random controls at `0` unless a deliberately offset or scaled pixel mask is needed.
7. Run the result through `Histogram Scan` to isolate a percentage of pixels, for example around `50%`.
8. Use the mask to split procedural effects across original Minecraft pixels.

Common uses:
- Randomly choose half the original pixels for one treatment and the other half for another.
- Break up repeated plank, dirt, stone, grass, snow, or ice detail.
- Drive color, height, roughness, normal intensity, crack placement, or grain direction.
- Create per-pixel masks without losing the vanilla pixel read.

For a complementary split:
- Mask A: histogram-scanned `Tile Generator Grayscale`.
- Mask B: invert Mask A.
- Blend two procedural branches using Mask A.

## Directional Noise Split

For materials needing mixed grain directions:
1. Create Mask A with `Tile Generator Grayscale` + `Histogram Scan` at about `50%`.
2. Create horizontal directional noise branch.
3. Create vertical directional noise branch.
4. Blend horizontal and vertical branches using Mask A.
5. Keep the blend subtle in base color, stronger in height/roughness only if the result still reads as Minecraft.

Good uses:
- Wood planks with alternating grain direction.
- Bark, stripped logs, bamboo, shelves, hay, and other fibrous materials.
- Ice fracture/noise direction variation.

## Turning Preview Grain Into Roughness Variation

When a directional-noise split is temporarily connected to `ambient occlusion`
for visibility, move it to a real material output before continuing:
1. Keep the split as a grayscale material-variation mask, not as direct AO.
2. For dry wood, send the split through `Levels` and remap it to a
   medium-high roughness range, for example about `0.65-0.82`.
3. Drive `specular roughness` from that remapped output.
4. Generate AO from the tuned height with `HBAO` or an equivalent AO node.

This keeps AO tied to actual surface relief while allowing grain to affect
material response more strongly than base color.

## Pixel Region Discipline

At 1024x1024, each original 16x16 pixel becomes a 64x64 working region. Use procedural detail inside those regions, but avoid erasing the original 16x16 structure unless the block needs a smoother material read.

Practical rule:
- Large shape: original 16x layout.
- Medium shape: per-board/per-stone/per-region masks.
- Fine shape: procedural grain, scratches, pores, cracks, bubbles, frost, or roughness variation.

## Java LabPBR Normal Imports

Do not import the source pack's `_n` textures as ordinary Substance RGB tangent-space normals. The current source pack is LabPBR, where red/green store normal XY in DirectX/Y- convention, blue stores AO, and alpha stores height/displacement metadata. Substance normal nodes need the correct green/Y convention, and they expect blue to be normal Z for a regular RGB normal.

For a usable Substance height guide:
1. Run `python tools\normal_to_height_workset.py --limit <texture_folder>`.
2. Import the generated `upscaled_1024/*_height.png` grayscale texture.
3. Keep nearest-neighbor block structure intact.
4. Use the extracted alpha height as the Minecraft parity height reference, then add procedural material height and generate a fresh final normal from the combined height.

Use `--green-invert true` only when diagnosing or converting an OpenGL/Y+ input. For this pack, `--green-invert auto` resolves to no flip because LabPBR specifies DirectX/Y- normals.

## Editable Graph vs Render Artifact

Use `.sbs` files as the editable Substance Designer source. Use `.sbsar`
files only as cooked render/runtime artifacts.

For this workspace, regenerate preview maps with:

```powershell
.\tools\render_substance_workset.ps1 <texture_name>
```

The script:
- reads `work/texture_workset/<texture>/substance/<texture>.sbs`
- cooks a temporary `.sbsar` into `preview/sat/cooked/`
- renders graph outputs into `preview/sat/render/`
- writes `preview/sat/EDIT_THIS_GRAPH.md` with the exact `.sbs` path to edit

Do not manually edit the `.sbsar`; reopen the `.sbs`, change the graph, then
rerun the script.
