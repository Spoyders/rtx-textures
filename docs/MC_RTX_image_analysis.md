# MC_RTX Image Analysis

## Art Direction

The guide is not asking for pure photoreal replacement textures. It repeatedly shows the vanilla pixels acting as the structure, with PBR material detail layered inside that structure.

Key reads from the images:
- Preserve block identity and the recognizable vanilla layout.
- Add organicity and volume without replacing the original texture intent.
- Use the original pixel blocks as structural support for PBR surfaces.
- Add real material response: bevels, cracks, roughness shifts, edge wear, scratches, pores, local surface height, and material-specific imperfections.
- Let RTX lighting reveal the material work through normals, height-like forms, roughness/specular differences, and AO.
- Keep texture tiling clean across repeated blocks.
- Strong PBR contrast is expected to be tuned in-engine, not judged only from flat texture previews.

## Resolution

The guide compares 128x128 and 256x256 as examples of style/detail tradeoffs:
- `128x128`: stronger pixel style, less visible PBR.
- `256x256`: more fine detail, better for cracks, scratches, wood grain, mortar breakup, and visible PBR.

For this workspace, ignore the PDF's texture-size restriction as a production constraint. Author at `1024x1024` when useful for Substance graph control and downscale only after review if a texture becomes too busy, too realistic, or too expensive. Keep the PDF's lesson: lower effective detail preserves pixel art, while higher effective detail makes PBR easier to see.

## Substance Designer Implications

Use the original 16x texture as a mask/layout source:
- Nearest-neighbor upscale to preserve pixel regions. At 1024x1024, each original 16x pixel becomes a 64x64 working region, which is useful for mask cleanup and procedural detail placement.
- Build masks per material region or plank/brick/stone cell.
- Use procedural detail inside those regions.
- Add bevel/height differences along the original pixel boundaries.
- Derive normal, AO, roughness/specular from the material graph, then compare against the source `_n` and `_s` maps.
- Create grayscale variation and normal-angle variation from the base texture only where it preserves the original pixel intent.
- Mix broad pixel extrusions with realistic material surfaces, for example wood grain, ceramic roughness, mortar breakup, dirt clumps, small cracks, pores, scratches, and worn edges.
- Treat generated height maps and procedural masks as authoring sources for the final packed PBR maps, not necessarily as standalone shipped textures.

The examples show brick and dirt/grass with meaningful extrusion, but the same principle applies to wood: plank boundaries should carry height, individual planks should vary slightly, and fine detail should sit inside the original plank shapes.

## Oak Planks Read

For `oak_planks`, the PDF supports this direction:
- Keep the vanilla plank bands and 16x pixel value pattern as the main identity.
- Use `oak_planks_height.png` as the blocky extracted height/parallax guide from the source pack.
- Add subtle procedural wood fibers inside the 16x pixel cells, not across the texture as one continuous scanned board.
- Use the random 16x pixel mask to vary grain direction, roughness/smoothness, and small height response.
- Avoid a fully photoreal floor-board material; the output should still read as Minecraft planks with richer RTX response.
