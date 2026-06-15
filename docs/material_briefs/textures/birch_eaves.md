# Birch Eaves

Status: `scaffold`

## Texture

- Workset slug: `birch_eaves`
- Spreadsheet task name(s): Birch eaves
- Spreadsheet area count: 1
- Category: `wood_planks`

## Source Paths

| Matched material | Source files copied into workset |
| --- | --- |
| `block/birch_planks.png` | `block/birch_planks.png<br>block/birch_planks_n.png<br>block/birch_planks_s.png` |
| `block/birch_trapdoor.png` | `block/birch_trapdoor.png<br>block/birch_trapdoor_n.png<br>block/birch_trapdoor_s.png` |
| `item/birch_trapdoor.png` | `item/birch_trapdoor.png` |

Expected workset paths:
- `work/texture_workset/birch_eaves/source_16/`
- `work/texture_workset/birch_eaves/upscaled_1024/`
- `work/texture_workset/birch_eaves/substance/`
- `work/texture_workset/birch_eaves/preview/sat/render/`
- `work/texture_workset/birch_eaves/export/`

## Real-World Material Reference

Planed wood boards with visible directional grain, board seams, minor dents, and dry finish.

Research before authoring:
- Confirm the closest real material target for each visible region.
- Collect 2-4 reference observations: grain/crack/pore scale, edge wear, roughness, translucency, metal/glass/emissive behavior where applicable.
- Record any material split that should become a mask in Substance Designer.

## Vanilla Visual Identity To Preserve

- Preserve the vanilla Minecraft 16x layout and recognizable silhouette/pattern for `birch_eaves`.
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

- Research status: not started.
- Graph status: not started.
- Preview status: not started.
- Export status: not started.
- Reviewer notes:
  - TBD
