# Spruce Planks

Status: `authored` — graph rebuilt (CLI), preview rendered at 1024, export packed; pending in-engine visual review.

## Texture

- Workset slug: `spruce_planks`
- Spreadsheet task name(s): Spruce Planks
- Spreadsheet area count: 7
- Category: `wood_planks`

## Source Paths

| Matched material | Source files copied into workset |
| --- | --- |
| `block/spruce_planks.png` | `block/spruce_planks.png<br>block/spruce_planks_n.png<br>block/spruce_planks_s.png` |

Expected workset paths:
- `work/texture_workset/spruce_planks/source_16/`
- `work/texture_workset/spruce_planks/upscaled_1024/`
- `work/texture_workset/spruce_planks/substance/`
- `work/texture_workset/spruce_planks/preview/sat/render/`
- `work/texture_workset/spruce_planks/export/`

## Real-World Material Reference

Planed wood boards with visible directional grain, board seams, minor dents, and dry finish.

Research before authoring:
- Confirm the closest real material target for each visible region.
- Collect 2-4 reference observations: grain/crack/pore scale, edge wear, roughness, translucency, metal/glass/emissive behavior where applicable.
- Record any material split that should become a mask in Substance Designer.

## Vanilla Visual Identity To Preserve

- Preserve the vanilla Minecraft 16x layout and recognizable silhouette/pattern for `spruce_planks`.
- Use the source pixels as structural masks, not disposable source noise.
- Keep color family and high-level contrast close enough that the block reads correctly at a glance.
- For multi-material textures, preserve each named source material listed above.

## Intended PBR Properties

Medium-high roughness, no metalness, subtle board height offsets, seam AO, restrained grain normal.

Baseline LabPBR/export intent:
- Non-metal materials keep metalness/F0 conservative unless the category calls for metal or gem response.
- Authored height is an intermediate/packing source, not a shipped standalone Minecraft texture.
- AO should come from final height/relief where possible, not arbitrary color darkening.

## Substance Graph / Node Strategy

Reuse plank graph pattern: imported vanilla/upscaled base as layout, 16x Tile Generator masks, directional grain split, extracted LabPBR height, generated normal/AO, roughness remap.

Setup guidance:
- Start from imported 1024x base color and generated `_height.png` where available.
- Use 16x-aligned masks to preserve Minecraft pixel regions.
- Generate final normals from authored height rather than importing source LabPBR `_n` as an ordinary RGB normal.
- Keep graph groups named by function: `Input Reference`, `Masks`, `Material Detail`, `Height/Normal/AO`, `PBR Outputs`.

## Shared Category Rules

Preserve plank bands and 16x pixel identity. Do not turn into a scanned floor material.

Category docs to check before authoring:
- `docs/material_workflows/README.md`
- `docs/material_workflows/substance_node_tips.md`
- `docs/material_workflows/normal_to_height.md`
- Category-specific file in `docs/material_workflows/` when present or created.

## Export Packing Notes

Final Java-style output should remain:
- `<texture>.png` = base color
- `<texture>_n.png` = LabPBR packed normal/AO/height support map
- `<texture>_s.png` = LabPBR packed smoothness/F0/material support map

LabPBR/project convention:
- `_n` red/green = normal XY
- `_n` blue = AO
- `_n` alpha = authored height/displacement metadata
- `_s` red = perceptual smoothness
- `_s` green = F0/metal selection
- `_s` blue = porosity/subsurface
- `_s` alpha = emissive

Do not ship generated `<texture>_height.png` as a standalone resource-pack texture unless a later runtime explicitly requires it.

## Visual QA Checklist

- Vanilla identity readable at block distance.
- 16x pixel structure still supports the material.
- No generic procedural noise overriding source layout.
- Tile edges repeat cleanly.
- Height/normal intensity is not harsh at seams.
- Roughness/smoothness variation matches the material.
- LabPBR channels are intentionally packed and documented.
- Any alpha, transparency, emissive, or animation behavior has been checked.

## Manual Review Notes

- Research status: done. Same plank layout as oak. Real target: darker spruce — visibly stronger/longer grain lines, drier and slightly rougher surface, but still readable as vanilla spruce planks.
- Graph status: done. `tools/build_plank_sbs.py spruce_planks --grain-contrast-lo 0.30 --grain-contrast-hi 0.70 --grain-height-op 0.045 --grain-height-blur 0.5 --seam-height 0.40 --rough-lo 0.72 --rough-hi 0.86 --rough-seam 0.90`. Tuned vs oak: stronger grain, rougher surface. NOT a clone of oak.
- Preview status: done. `work/texture_workset/spruce_planks/preview/sat/render/` — dark base preserved, grain more visible than oak/birch but still controlled, seams soft.
- Export status: done. `work/texture_workset/spruce_planks/export/`. `_s` smoothness mean lowest of the three (roughest), as intended.
- Reviewer notes:
  - Verify spruce grain does not read as noisy at block distance under RTX; reduce `--grain-height-op` if it does.
