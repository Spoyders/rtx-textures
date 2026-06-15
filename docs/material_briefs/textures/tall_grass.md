# Tall Grass

Status: `scaffold`

## Texture

- Workset slug: `tall_grass`
- Spreadsheet task name(s): Tall Grass
- Spreadsheet area count: 2
- Category: `organic_plant`

## Source Paths

| Matched material | Source files copied into workset |
| --- | --- |
| `block/grass/grass_grass_tall/tall_grass_atlas.png` | `block/grass/grass_grass_tall/tall_grass_atlas.png<br>block/grass/grass_grass_tall/tall_grass_atlas_n.png<br>block/grass/grass_grass_tall/tall_grass_atlas_s.png` |
| `block/grass/grass_grass_tall/tall_grass_atlas-a.png` | `block/grass/grass_grass_tall/tall_grass_atlas-a.png<br>block/grass/grass_grass_tall/tall_grass_atlas-a_n.png<br>block/grass/grass_grass_tall/tall_grass_atlas-a_s.png` |
| `block/grass/grass_grass_tall/tall_grass_atlas-b.png` | `block/grass/grass_grass_tall/tall_grass_atlas-b.png<br>block/grass/grass_grass_tall/tall_grass_atlas-b_s.png` |
| `block/grass/grass_grass_tall/tall_grass_atlas-b_n .png` | `block/grass/grass_grass_tall/tall_grass_atlas-b_n .png` |
| `block/tall_grass_atlas.png` | `block/tall_grass_atlas.png<br>block/tall_grass_atlas_n.png<br>block/tall_grass_atlas_s.png` |
| `block/tall_grass_atlas-a.png` | `block/tall_grass_atlas-a.png<br>block/tall_grass_atlas-a_n.png<br>block/tall_grass_atlas-a_s.png` |
| `block/tall_grass_atlas-b.png` | `block/tall_grass_atlas-b.png<br>block/tall_grass_atlas-b_s.png` |
| `block/tall_grass_atlas-b_n .png` | `block/tall_grass_atlas-b_n .png` |
| `block/tall_grass_bottom.png` | `block/tall_grass_bottom.png<br>block/tall_grass_bottom_n.png<br>block/tall_grass_bottom_s.png` |
| `block/tall_grass_top.png` | `block/tall_grass_top.png<br>block/tall_grass_top_n.png<br>block/tall_grass_top_s.png` |

Expected workset paths:
- `work/texture_workset/tall_grass/source_16/`
- `work/texture_workset/tall_grass/upscaled_1024/`
- `work/texture_workset/tall_grass/substance/`
- `work/texture_workset/tall_grass/preview/sat/render/`
- `work/texture_workset/tall_grass/export/`

## Real-World Material Reference

Leaves, flowers, coral, mushrooms, foliage, stems, or other soft organic material.

Research before authoring:
- Confirm the closest real material target for each visible region.
- Collect 2-4 reference observations: grain/crack/pore scale, edge wear, roughness, translucency, metal/glass/emissive behavior where applicable.
- Record any material split that should become a mask in Substance Designer.

## Vanilla Visual Identity To Preserve

- Preserve the vanilla Minecraft 16x layout and recognizable silhouette/pattern for `tall_grass`.
- Use the source pixels as structural masks, not disposable source noise.
- Keep color family and high-level contrast close enough that the block reads correctly at a glance.
- For multi-material textures, preserve each named source material listed above.

## Intended PBR Properties

Usually non-metallic, rough to semi-waxy, thin-surface/subsurface or porosity notes where useful.

Baseline LabPBR/export intent:
- Non-metal materials keep metalness/F0 conservative unless the category calls for metal or gem response.
- Authored height is an intermediate/packing source, not a shipped standalone Minecraft texture.
- AO should come from final height/relief where possible, not arbitrary color darkening.

## Substance Graph / Node Strategy

Preserve cutout/alpha silhouette where present; use color-region masks, fine veins/fibers/coral pores, and low-amplitude normals.

Setup guidance:
- Start from imported 1024x base color and generated `_height.png` where available.
- Use 16x-aligned masks to preserve Minecraft pixel regions.
- Generate final normals from authored height rather than importing source LabPBR `_n` as an ordinary RGB normal.
- Keep graph groups named by function: `Input Reference`, `Masks`, `Material Detail`, `Height/Normal/AO`, `PBR Outputs`.

## Shared Category Rules

Alpha/cutout behavior must remain compatible with the source texture.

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
