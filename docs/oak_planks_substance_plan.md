# Oak Planks Substance Plan

## Goal

Create a 1024x1024 oak planks material that still reads as vanilla `oak_planks`, but has RTX-visible plank separation, wood grain, edge beveling, roughness variation, and subtle surface damage.

## Source Inputs

Use files from:
- `work/texture_workset/oak_planks/upscaled_1024/block/oak_planks.png`
- `work/texture_workset/oak_planks/upscaled_1024/block/oak_planks_n.png`
- `work/texture_workset/oak_planks/upscaled_1024/block/oak_planks_s.png`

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
2. Use grayscale conversion and levels to isolate major plank values and seam lines.
3. Make a seam mask from dark plank boundaries, then blur/slope/bevel it for plank edge height.
4. Add `Tile Generator Grayscale` at `16 x 16`; set `Pattern > Pattern Specific` to `0`, set `Luminance Random` to `1`, then use `Histogram Scan` around `0.50` for a roughly half-white pixel mask.
5. Add two directional wood-noise branches: one horizontal/right-left and one vertical/up-down.
6. Blend the two directional branches with the 50% Tile Generator Grayscale mask.
7. Blend low-strength fine noise into height and roughness, not heavily into base color.
8. Add per-plank color variation with a low-frequency mask so boards differ subtly.
9. Keep metallic at 0.
10. Use roughness in the medium-high range for dry wood, with slightly glossier worn/smooth spots.
11. Generate normal from height and compare with the source `_n` map to avoid overstrength.

## Export Names

Until the final runtime convention is confirmed, export at 1024x1024 beside the inherited Java naming:
- `oak_planks.png`
- `oak_planks_n.png`
- `oak_planks_s.png`

Keep Substance graph files in:
- `work/texture_workset/oak_planks/substance/`
