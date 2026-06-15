# Ice

Status: `authored` (v1 rendered + exported 2026-06-15; pending in-engine review)

## Authored Notes (v1)

- Pilot texture for the ice category. Graph: `tools/build_ice_sbs.py ice` (defaults
  tuned for this texture). See `docs/material_workflows/ice.md` for full method.
- Source `_height.png` is flat 255 (no relief) → height built fully procedurally.
- Identity preserved: vanilla blue mottle passed straight to base_color; near-flat
  surface, faint diagonal fracture, sparse bubbles, light frost.
- **Transparency: base-color alpha = 190 (vanilla translucent), `_s` blue = 0.**
  Export: `--keep-base-alpha --sss-mode none --f0 5`. Exported smoothness 190.

## Texture

- Workset slug: `ice`
- Spreadsheet task name(s): Ice
- Spreadsheet area count: 1
- Category: `ice`

## Source Paths

| Matched material | Source files copied into workset |
| --- | --- |
| `block/ice.png` | `block/ice.png<br>block/ice_n.png<br>block/ice_s.png` |

Expected workset paths:
- `work/texture_workset/ice/source_16/`
- `work/texture_workset/ice/upscaled_1024/`
- `work/texture_workset/ice/substance/`
- `work/texture_workset/ice/preview/sat/render/`
- `work/texture_workset/ice/export/`

## Real-World Material Reference

Layered frozen water with cloudy depth, cracks, bubbles, and frosty surface variation.

Research before authoring:
- Confirm the closest real material target for each visible region.
- Collect 2-4 reference observations: grain/crack/pore scale, edge wear, roughness, translucency, metal/glass/emissive behavior where applicable.
- Record any material split that should become a mask in Substance Designer.

## Vanilla Visual Identity To Preserve

- Preserve the vanilla Minecraft 16x layout and recognizable silhouette/pattern for `ice`.
- Use the source pixels as structural masks, not disposable source noise.
- Keep color family and high-level contrast close enough that the block reads correctly at a glance.
- For multi-material textures, preserve each named source material listed above.

## Intended PBR Properties

Smooth but varied roughness, non-metallic, translucent/transmission intent documented before export, subtle normal cracks.

Baseline LabPBR/export intent:
- Non-metal materials keep metalness/F0 conservative unless the category calls for metal or gem response.
- Authored height is an intermediate/packing source, not a shipped standalone Minecraft texture.
- AO should come from final height/relief where possible, not arbitrary color darkening.

## Substance Graph / Node Strategy

Use pixel masks for cloudy regions, directional crack split, bubbles/frost, preserved vanilla ice pattern, and explicit transparency notes.

Setup guidance:
- Start from imported 1024x base color and generated `_height.png` where available.
- Use 16x-aligned masks to preserve Minecraft pixel regions.
- Generate final normals from authored height rather than importing source LabPBR `_n` as an ordinary RGB normal.
- Keep graph groups named by function: `Input Reference`, `Masks`, `Material Detail`, `Height/Normal/AO`, `PBR Outputs`.

## Shared Category Rules

Avoid making ice look like plain glass or noisy stone.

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

- Research status: done (vanilla measured; `_height` flat, alpha 190, `_s` blue 0).
- Graph status: authored — `tools/build_ice_sbs.py` (defaults).
- Preview status: rendered — `work/texture_workset/ice/preview/sat/render/`.
- Export status: exported — `work/texture_workset/ice/export/`.
- Reviewer notes:
  - Confirm translucency (alpha 190) + glossy read under RTX/LabPBR shader.
  - AO branch slightly speckly; soften if visible in-engine.
