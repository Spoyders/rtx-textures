# Oak Planks Substance Plan

## Goal

Create a 1024x1024 oak planks material that still reads as vanilla `oak_planks`, but has RTX-visible plank separation, wood grain, edge beveling, roughness variation, and subtle surface damage.

The `MC_RTX.pdf` direction is to keep the original texture intent and use pixels as structural support for PBR surfaces. For oak planks, ignore the PDF's 128/256 texture-size restriction, but keep the style lesson: higher-detail PBR must remain subordinate to the vanilla 16x plank identity.

## Source Inputs

Use files from:
- `work/texture_workset/oak_planks/upscaled_1024/block/oak_planks.png`
- `work/texture_workset/oak_planks/upscaled_1024/block/oak_planks_n.png`
- `work/texture_workset/oak_planks/upscaled_1024/block/oak_planks_s.png`
- `work/texture_workset/oak_planks/upscaled_1024/block/oak_planks_height.png`

## Graph Structure

Suggested outputs:
- Base Color
- Normal
- Height
- Roughness
- Metallic
- Specular or source-compatible `_s` map, depending on final packing
- AO

Suggested high-level node groups:
- `Input Reference`: imported upscaled base, normal, and spec maps.
- `Pixel/Plank Masks`: masks from original plank regions and seams.
- `Tile Generator Grayscale Direction Split`: 16x16 random pixel mask for mixed grain direction.
- `Board Variation`: per-plank color, height, and roughness offsets.
- `Wood Grain`: directional fiber detail, knots, pores, and subtle streaks.
- `Wear/Damage`: scratches, dents, softened edges, and darker dirt in seams.
- `PBR Outputs`: final channel conversion and export nodes.

## Practical Node Approach

1. Import the 1024x base color bitmap.
2. Import `oak_planks_height.png`, generated from the LabPBR `_n` alpha channel, and use it as the active height basis.
3. Use `Levels` on `oak_planks_height.png` only for small tuning, then connect it to the `height` output for preview/packing.
4. Generate the active normal from the tuned height with `Height to Normal` or `Normal From Height`.
5. Do not use the earlier base-color `Height - Seam Grooves` branch for the current pilot; it did not look good.
6. Add `Tile Generator Grayscale` at `16 x 16`; set `Pattern > Pattern Specific` to `0`, set `Luminance Random` to `1`, then use `Histogram Scan` around `0.50` for a roughly half-white pixel mask.
7. Add two directional wood-noise branches: one horizontal/right-left and one vertical/up-down.
8. Blend the two directional branches with the 50% Tile Generator Grayscale mask. Current pilot state has this `Random Pixel Grain Split` hooked to ambient occlusion for testing.
9. Current continuation: the `Random Pixel Grain Split` is no longer hooked directly to ambient occlusion. It now feeds a Levels node remapped to roughly `0.65-0.82` and drives `specular roughness` as medium-high dry oak variation.
10. Add per-plank color variation with a low-frequency mask so boards differ subtly.
11. Keep metallic at 0.
12. Use roughness in the medium-high range for dry wood, with slightly glossier worn/smooth spots.

From the PDF reread, prioritize combined PBR response over isolated map work:
- height/parallax from `oak_planks_height.png` preserves source-pack pixel extrusion
- normal from tuned height gives lighting response
- roughness/smoothness grain creates RTX-visible material variation
- subtle base-color grain supports the material without replacing vanilla colors
- AO should support crevices and material separation, not simply display the random 16x mask unprocessed. Current graph AO is HBAO from the tuned height branch.

## Export Interpretation

The graph may have a `height` output for Substance preview and channel packing, but the final Java resource pack should not ship a separate `oak_planks_height.png` unless a later runtime requires it.

For LabPBR-style export:
- `oak_planks.png`: base color.
- `oak_planks_n.png`: packed normal/AO/height support map; the authored height belongs in the alpha channel.
- `oak_planks_s.png`: packed specular/smoothness/material support map.

Keep `oak_planks_height.png` as an authoring/intermediate source created by `tools/normal_to_height_workset.py`.

## Export Names

Until the final runtime convention is confirmed, export at 1024x1024 beside the inherited Java naming:
- `oak_planks.png`
- `oak_planks_n.png`
- `oak_planks_s.png`

Keep Substance graph files in:
- `work/texture_workset/oak_planks/substance/`
