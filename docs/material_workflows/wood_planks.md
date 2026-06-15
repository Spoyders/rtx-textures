# Wood Planks Workflow

## Applies To

Primary family:
- `oak_planks`
- `birch_planks`
- `spruce_planks`
- `dark_oak_planks`
- `jungle_planks`
- `acacia_planks`
- `mangrove_planks`
- `cherry_planks`
- `bamboo_planks`
- `pale_oak_planks`
- `warped_planks`
- other plank-like variants where the Minecraft layout is similar

Most planks can share one graph structure with adjusted color, grain scale, roughness, and damage intensity.

## Core Intent

Keep the vanilla plank layout recognizable. The Substance graph should enhance:
- plank separation
- slight board height offsets
- beveled seams
- long wood grain
- roughness variation
- subtle scratches/dents
- per-board color variation

Avoid turning the texture into a generic photoreal floor. The 16x structure should remain visible.

## Oak Planks Pilot Setup

Use:
- `work/texture_workset/oak_planks/upscaled_1024/block/oak_planks.png`
- `work/texture_workset/oak_planks/upscaled_1024/block/oak_planks_n.png`
- `work/texture_workset/oak_planks/upscaled_1024/block/oak_planks_s.png`
- `work/texture_workset/oak_planks/upscaled_1024/block/oak_planks_height.png`

Recommended graph groups:
- `Input Reference`
- `Plank Masks`
- `Tile Generator Grayscale Pixel Masks`
- `Wood Grain Direction Split`
- `Board Variation`
- `Seams and Bevels`
- `Wear and Damage`
- `PBR Outputs`

## Tile Generator Grayscale Direction Split

Use the `Tile Generator Grayscale` method from `substance_node_tips.md`:
1. Create a `16 x 16` random tile mask.
2. Set `Pattern > Pattern Specific` to `0` for no stroke/gap.
3. Set `Luminance Random` to `1`.
4. Use `Histogram Scan` to select roughly `50%` of original pixels.
5. Branch A: horizontal/right-left directional wood noise.
6. Branch B: vertical/up-down directional wood noise.
7. Blend the two branches using the 50% mask.

Suggested use:
- Base color: very subtle, so grain does not overpower the vanilla colors.
- Height: subtle to medium, enough to catch RTX light.
- Roughness: stronger than base color, useful for realistic wood response.
- Normal: generated from height, then tuned down if the grain gets noisy.

## Oak Planks Pilot Graph

Use this as the first full Substance Designer graph before adapting the graph to other plank variants.

### Input Reference

Import the 1024x files as bitmaps:
- `oak_planks.png`: main color/layout reference.
- `oak_planks_n.png`: reference normal only; blend lightly or compare against the generated normal.
- `oak_planks_s.png`: source-compatible support map. For oak this is flat, so build useful roughness/specular variation procedurally.

Keep the graph at `1024 x 1024`. Each vanilla pixel is a `64 x 64` working cell.

### Layout and Pixel Masks

Build masks from the imported base color and from procedural 16x alignment:
1. `Bitmap oak_planks.png` -> `Grayscale Conversion`.
2. `Levels` or `Histogram Scan` to isolate darker plank seams and dark pixel regions.
3. For seam mask, put `Invert Grayscale` before `Histogram Scan` if the dark seams remain black and the plank surface turns white. Target white seams on black plank surface, then use `Blur HQ Grayscale` at about `1-3 px` and `Levels` to tighten.
4. For pixel-random mask, add `Tile Generator Grayscale` at `16 x 16`, set `Pattern > Pattern Specific` to `0`, set `Luminance Random` to `1`, then use `Histogram Scan` at about `0.50` position to select roughly half the original pixels.
5. Create the complement with `Invert Grayscale`.

The seam mask should define board structure. The Tile Generator Grayscale mask should only decide which procedural detail branch applies inside each 64x64 pixel cell.

### Wood Grain Direction Split

Create two grain branches and blend them with the Tile Generator Grayscale mask:
- Branch A, right-left grain: `Anisotropic Noise`, `Directional Noise`, or stretched `Clouds 2`/`Perlin Noise` through `Directional Warp`, stretched horizontally.
- Branch B, up-down grain: same node chain, rotated `90 degrees` or transformed with `2D Transform`.

Suggested starting values:
- Horizontal grain scale: long, fine bands; avoid large swirls.
- Vertical grain scale: same density as horizontal so the branch switch does not look like a separate material.
- Add a shared low-strength `Slope Blur Grayscale` or `Directional Warp` using fine noise to break perfectly straight bands.
- Blend Branch A and Branch B with the 50% Tile Generator Grayscale mask.

Use this blended grain differently per output:
- Base color opacity: `0.05-0.12`.
- Height opacity: `0.10-0.25`.
- Roughness opacity: `0.20-0.40`.

### Height

Build height in layers:
1. Base board plane from grayscale oak color, normalized with `Levels`.
2. Per-pixel/per-board variation from `Tile Generator Grayscale 16 x 16`, softened only slightly so the pixel structure remains readable.
3. Seam depression: subtract the seam mask from height.
4. Edge bevel: run the seam mask through `Bevel` or `Distance` + `Levels`, then blend as a shallow raised/rounded edge around plank borders.
5. Grain height: add the directional split grain at low strength.
6. Damage: add sparse scratches and dents with `Directional Scratches`, `BnW Spots`, or thin warped noise, masked so they do not dominate every pixel.

Target read:
- Plank seams should be the strongest height feature.
- Wood grain should catch RTX light but not create wavy plank silhouettes.
- Damage should be occasional and shallow.

If seam extraction from base color gives poor results, use the source normal as a height guide instead:
1. Run `python tools\normal_to_height_workset.py --limit oak_planks`.
2. Import `upscaled_1024/block/oak_planks_height.png`.
3. Use `Levels` only for small tuning; the generated map is the original `_n` alpha height, not normalized reconstruction.
4. Blend this recovered height with the vanilla grayscale height base at low-to-medium opacity.
5. Add new procedural grain/damage height on top, then generate the final normal from the combined height.

The source Java `_n` is LabPBR, where blue is AO and alpha is height metadata. Substance's regular Normal to Height nodes can misread the RGB channels. Treat the extracted alpha as the source-pack Minecraft height reference, then build stronger final material height procedurally where the source height is too flat.

### Normal and AO

Generate the main normal from final height:
1. `Height to Normal World Units` or `Normal From Height`.
2. Start with low-to-medium intensity.
3. Compare against `oak_planks_n.png`; if blending source normal, use `Normal Combine` at low opacity so the generated seam/grain normal remains primary.
4. Generate AO from height with `Ambient Occlusion`/`HBAO` and keep it subtle, mostly visible in seams and deeper dents.

If the normal looks noisy at block distance, reduce grain height before lowering seam depth.

### 3D Preview Notes

The `height` output may not visibly deform the 3D preview unless the viewport material/shader has height, parallax, or tessellation/displacement preview enabled and the height scale is above `0`. For quick feedback, generate a normal from the current height with `Normal From Height` or `Height to Normal World Units` and connect it to the `normal` output; lighting changes from the normal are easier to judge while building the graph.

### Base Color

Start from imported `oak_planks.png`, then layer controlled variation:
1. Use `HSL`/`Gradient Map` adjustments for a warm oak tint without changing the vanilla value pattern.
2. Add per-board or per-pixel color offsets from the `16 x 16` Tile Generator Grayscale and/or a row/plank mask.
3. Add the blended directional grain as multiply/overlay at very low opacity.
4. Darken seams using the seam mask.
5. Add tiny darker scratch/dent color only where damage exists.

Avoid strong procedural knots for this pilot. Oak planks should still read like Minecraft's simple plank bands, not scanned flooring.

### Roughness and Specular

For dry oak, roughness should be medium-high with small variation:
1. Start roughness around `0.65-0.80`.
2. Make seams and dirtier/darker damaged areas slightly rougher.
3. Make rubbed/high plank centers slightly smoother, but avoid glossy wood.
4. Use the directional grain split more strongly in roughness than in base color.
5. Metallic stays `0`.

Until final `_s` packing is confirmed, preserve the inherited filename and document the channel intent in the graph. For the current Java-style support map, export `oak_planks_s.png` from the graph using the project's chosen packing once confirmed; if still unconfirmed, keep a clearly named roughness/specular working output inside the Substance package.

### Export Setup

Create outputs for:
- `basecolor` -> `oak_planks.png`
- `normal` -> `oak_planks_n.png`
- `height` -> working review/export if needed
- `roughness` -> working review/export or channel-packed into `_s`
- `metallic` -> constant black or packed channel
- `ao` -> working review/export or packed channel
- source-compatible support output -> `oak_planks_s.png`

Export first to:
- `work/texture_workset/oak_planks/export/`

Keep the graph in:
- `work/texture_workset/oak_planks/substance/`

When this pilot reads correctly in-engine, expose these parameters for reuse: base tint, seam depth, bevel width, grain strength, roughness range, scratch amount, damage seed, and Tile Generator Grayscale seed.

## Shared Plank Graph Strategy

Build one master plank graph and expose parameters:
- base tint
- grain tint
- seam darkness
- plank bevel height
- grain strength
- scratch amount
- roughness range
- damage seed

Then duplicate/adapt for plank variants. For most wood types, change color/tint and grain contrast first before changing graph structure.

## Export

Until final packing is confirmed, export inherited Java-style names:
- `<texture>.png`
- `<texture>_n.png`
- `<texture>_s.png`

Author at 1024x1024. Downscale only after in-engine review or if final pack budget requires it.
