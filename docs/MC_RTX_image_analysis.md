# MC_RTX Image Analysis

## Art Direction

The guide is not asking for pure photoreal replacement textures. It repeatedly shows the vanilla pixels acting as the structure, with PBR material detail layered inside that structure.

Key reads from the images:
- Preserve block identity and the recognizable vanilla layout.
- Add real material response: bevels, cracks, roughness shifts, edge wear, scratches, pores, and local surface height.
- Let RTX lighting reveal the material work through normals, height-like forms, roughness/specular differences, and AO.
- Keep texture tiling clean across repeated blocks.

## Resolution

The guide compares 128x128 and 256x256:
- `128x128`: stronger pixel style, less visible PBR.
- `256x256`: more fine detail, better for cracks, scratches, wood grain, mortar breakup, and visible PBR.

Recommended default for this workspace: author at `1024x1024`, then downscale to `256x256` or `128x128` only when a texture becomes too busy, too realistic, or too expensive.

## Substance Designer Implications

Use the original 16x texture as a mask/layout source:
- Nearest-neighbor upscale to preserve pixel regions. At 1024x1024, each original 16x pixel becomes a 64x64 working region, which is useful for mask cleanup and procedural detail placement.
- Build masks per material region or plank/brick/stone cell.
- Use procedural detail inside those regions.
- Add bevel/height differences along the original pixel boundaries.
- Derive normal, AO, roughness/specular from the material graph, then compare against the source `_n` and `_s` maps.

The examples show brick and dirt/grass with meaningful extrusion, but the same principle applies to wood: plank boundaries should carry height, individual planks should vary slightly, and fine detail should sit inside the original plank shapes.
