# Blue Ice

Status: `authored` (v1 rendered + exported 2026-06-15; pending in-engine review)

## Authored Notes (v1)

- Adapted from the `ice` pilot (tuned, not cloned). Smoothest/densest: lowest
  roughness band (0.06–0.20), minimal frost, fewer/shallower surface cracks,
  flattest normal (h2n surface 420), strongest internal cloud. Blue tint comes
  from the vanilla bitmap (already deep blue). See `docs/material_workflows/ice.md`.
- Source `_height.png` flat 255 → procedural height.
- **Opaque (alpha 255); internal depth via LabPBR `_s` subsurface scattering**
  (higher floor than packed). Export: `--sss-mode mask --sss-blue-lo 215 --f0 6`.
  Exported `_s` blue 242–255, smoothness 213 (smoothest of the three).

## Texture

- Workset slug: `blue_ice`
- Spreadsheet task name(s): Blue Ice
- Spreadsheet area count: 2
- Category: `ice`

## Source Paths

| Matched material | Source files copied into workset |
| --- | --- |
| `block/blue_ice.png` | `block/blue_ice.png<br>block/blue_ice_n.png<br>block/blue_ice_s.png` |

Expected workset paths:
- `work/texture_workset/blue_ice/source_16/`
- `work/texture_workset/blue_ice/upscaled_1024/`
- `work/texture_workset/blue_ice/substance/`
- `work/texture_workset/blue_ice/preview/sat/render/`
- `work/texture_workset/blue_ice/export/`

## Real-World Material Reference

Layered frozen water with cloudy depth, cracks, bubbles, and frosty surface variation.

Research before authoring:
- Confirm the closest real material target for each visible region.
- Collect 2-4 reference observations: grain/crack/pore scale, edge wear, roughness, translucency, metal/glass/emissive behavior where applicable.
- Record any material split that should become a mask in Substance Designer.

## Vanilla Visual Identity To Preserve

- Preserve the vanilla Minecraft 16x layout and recognizable silhouette/pattern for `blue_ice`.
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

- Research status: done (vanilla measured; `_height` flat, opaque, `_s` blue 255, smoothness uniform 233).
- Graph status: authored — `tools/build_ice_sbs.py blue_ice` (see ice.md command).
- Preview status: rendered — `work/texture_workset/blue_ice/preview/sat/render/`.
- Export status: exported — `work/texture_workset/blue_ice/export/`.
- Reviewer notes:
  - Confirm it reads smooth/glassy but not pure glass under RTX/LabPBR shader.
  - Roughness is low (0.06–0.20); raise slightly if it looks too mirror-like.
