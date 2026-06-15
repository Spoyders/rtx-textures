# RTX Texture Production Context

## Project

This workspace is for producing upgraded Minecraft Java resource-pack textures for an NVIDIA RTX-related content build. The deliverable focus is vanilla-recognizable textures with stronger PBR support, authored at a higher working resolution and exported back into Minecraft-compatible resource-pack files.

Primary constraints:
- Preserve the original Minecraft texture identity and readable pixel structure.
- Add material volume, surface breakup, roughness/specular contrast, and normal detail.
- Prefer 1024x1024 working textures in Substance Designer, then downscale final exports as needed. The RTX guide compares 128x128 and 256x256, but Substance authoring benefits from higher-resolution procedural detail and non-destructive downscaling.
- Keep the process repeatable because there are many textures and multiple AI/human sessions will touch this workspace.

## Important Paths

- `references/MC_RTX.pdf` - NVIDIA/Lightspeed art proposal.
- `references/mc_rtx_images/` - rendered image pages from the PDF for visual reference.
- `planning/Nvidia_Build.xlsx` - build-area texture list.
- `source_packs/vanilla_mashup_pbr_16x/assets/minecraft/textures/` - immutable 16x vanilla PBR source textures.
- `work/texture_workset/` - spreadsheet-driven extracted texture folders.
- `exports/` - final resource-pack-ready outputs.
- `archive/` - generated archives of non-working or untouched source material.
- `tools/` - repeatable helper scripts.
- `docs/material_workflows/` - reusable Substance Designer notes by node technique and material category.

## Standing Documentation Rule

When a repeatable Substance Designer technique, material graph pattern, export convention, or category workflow is discovered, document it automatically in `docs/material_workflows/` before the session ends. Do this even if it was not explicitly requested.

Use:
- `docs/material_workflows/substance_node_tips.md` for reusable node tricks.
- An existing category file, such as `wood_planks.md` or `ice.md`, for material-family workflows.
- A new category file when the technique applies to a new material family.

Keep notes practical: inputs, node groups, key parameters, masks, output maps, and what to reuse on similar blocks.

## Source Pack Convention

The 16x PBR pack uses Java resource-pack texture naming:
- `name.png` - base color/albedo.
- `name_n.png` - normal map.
- `name_s.png` - specular/PBR support map from the source pack.

Treat the source pack as read-only. Copy source files into `work/texture_workset/<texture_name>/source_16/` before editing or upscaling.

## RTX Guide Notes From `MC_RTX`

Visual target:
- Keep the original intent but add organicity and volume.
- Use the original pixels as structural support for PBR surfaces.
- Add material mixing: wood grain, brick/mortar separation, stone chips, dirt/grass breakup, metal/glass reflections.
- Add organic extrusion and randomized pixel-level depth so lighting reads clearly in RTX.
- PBR must be visible in-engine, not only in flat texture previews.

Resolution guidance:
- 128x128 keeps the stronger pixel-art style but can hide subtle PBR work.
- 256x256 allows fine cracks, scratches, pores, bevels, roughness changes, and more visible PBR.
- Ignore the PDF's 128/256 texture-size restriction as a hard production constraint for this workspace. Treat it as a style/detail comparison only.
- 1024x1024 is the current workspace authoring target so Substance graphs have enough pixel density for masks, bevels, grain, and scratches. Export/downscale later if a texture reads too realistic, too noisy, or too expensive.

Substance Designer workflow implied by the guide:
- Upscale the base texture first.
- Build/adjust base color, normal, specular/roughness, AO, and other PBR layers.
- Use the original pixel blocks as masks/layout anchors.
- Combine pixel-block extrusions with realistic material surfaces.
- Preview under lighting frequently.

## Recommended Working Loop

1. Run `tools/extract_texture_workset.py` after the spreadsheet changes.
2. Run `tools/upscale_workset.py --target-size 1024` to generate Substance-ready imports.
3. For each texture, work inside `work/texture_workset/<texture_name>/`.
4. Put Substance files in that texture folder's `substance/` directory.
5. Export final maps into that texture folder's `export/` directory.
6. Copy approved exports into `exports/resource_pack/assets/minecraft/textures/...`.

## Current Workset State

Last generated in this workspace:
- Spreadsheet entries: 319 total, 215 unique names.
- Matched source material rows: 325.
- Unmatched spreadsheet names: 0.
- Copied source files: 790 unique pack files.
- Upscaled working files: 848 files at 1024x1024 or proportional height for non-square textures.
- Unused source material archive: `archive/vanilla_mashup_pbr_16x_rest.zip`.

Generated reports:
- `work/texture_workset/_manifest.csv`
- `work/texture_workset/_manifest.json`
- `work/texture_workset/_unmatched.csv`
- `work/texture_workset/_upscale_1024.csv`

## Pilot Texture: `oak_planks`

Use `oak_planks` as the first Substance Designer proof of process.

Starting files:
- `work/texture_workset/oak_planks/source_16/block/oak_planks.png`
- `work/texture_workset/oak_planks/source_16/block/oak_planks_n.png`
- `work/texture_workset/oak_planks/source_16/block/oak_planks_s.png`
- `work/texture_workset/oak_planks/upscaled_1024/block/oak_planks.png`
- `work/texture_workset/oak_planks/upscaled_1024/block/oak_planks_n.png`
- `work/texture_workset/oak_planks/upscaled_1024/block/oak_planks_s.png`

Initial Substance direction:
- Import the 1024x base color as the main layout reference.
- Create plank masks from the original plank boundaries, not from a fully procedural plank generator.
- Add subtle per-board height offsets, bevels at plank seams, long-grain fiber noise, small dents/scratches, and controlled color variation.
- Keep seams straight and block-readable. Avoid making it look like a generic photoreal wood floor.
- Export at 1024x1024 first. Downscale only if it loses the Minecraft read or the final pack budget requires it.

Related workflow docs:
- `docs/material_workflows/substance_node_tips.md`
- `docs/material_workflows/wood_planks.md`

## Open Decisions

- Confirm final exported PBR channel packing expected by the runtime/resource pack target before bulk export.
- Confirm whether the final pack should be Java resource-pack PBR naming as inherited from the source pack or converted to another RTX-specific convention.
- Manually review unmatched spreadsheet texture names after extraction; some task names are build shorthand rather than exact Minecraft texture names.
