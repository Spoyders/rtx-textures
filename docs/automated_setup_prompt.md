We are working in C:\Users\koenp\Desktop\RTX-textures on a Minecraft Java RTX/PBR texture automation project for the NVIDIA Minecraft project.

Primary goal:
Fully automate creation of high-quality 1024x1024 upscaled Minecraft PBR textures, with editable Substance Designer .sbs files and rendered outputs for review. Quality is more important than quantity.

Fresh session rules:
- Treat any older path C:\Users\koenp\Desktop\RTX as outdated. Use C:\Users\koenp\Desktop\RTX-textures.
- Work category by category.
- Start with a small batch per category, ideally one pilot texture, then a few close variants after the process is proven.
- oak_planks is only a test setup and may be rebuilt from scratch.
- Do not optimize for a live Minecraft test pack yet. For now, focus on correct Substance graphs, rendered previews, and exported texture files.
- Author and export at 1024x1024 for now. Downscaling is a later decision.
- Preserve vanilla Minecraft recognition and 16x pixel identity while adding high-quality RTX/PBR material response.
- Use Minecraft pixels as structural masks, not as disposable source noise.
- Do not create one generic graph for all materials. Use category-appropriate graph patterns.

First read:
- CONTEXT.md
- docs/MC_RTX_image_analysis.md
- docs/material_workflows/README.md
- docs/material_workflows/substance_node_tips.md
- docs/material_workflows/normal_to_height.md
- docs/material_workflows/wood_planks.md
- docs/material_workflows/ice.md
- references/automation_toolkit.md

Local Substance automation:
- Substance CLI tools are installed at:
  C:\Program Files\Adobe\Adobe Substance 3D Designer\
- Use:
  - sbscooker.exe
  - sbsrender.exe
  - sbsupdater.exe if needed
- Use repo helper:
  .\tools\render_substance_workset.ps1 <texture_name>
- Editable graph path convention:
  work/texture_workset/<texture>/substance/<texture>.sbs
- Cooked .sbsar files are generated artifacts only:
  work/texture_workset/<texture>/preview/sat/cooked/
- Rendered Substance previews:
  work/texture_workset/<texture>/preview/sat/render/
- The preview script writes:
  work/texture_workset/<texture>/preview/sat/EDIT_THIS_GRAPH.md
- Never treat .sbsar as editable. Edit the .sbs, then rerender.

Research requirement:
Before building a category or texture, research:
1. What the vanilla Minecraft texture looks like and which visual identity must be preserved.
2. What real-world material the texture imitates.
3. Which Substance Designer nodes/techniques are appropriate for that material category.

Use reliable sources where useful:
- Minecraft Wiki or official Minecraft references for vanilla texture intent.
- Real material references for wood, stone, ice, metal, glass, dirt, plants, etc.
- Official Adobe Substance Designer docs for node behavior and PBR/material techniques.

Material documentation requirement:
Create or update a general material brief markdown file before or during implementation. It should describe each texture or category with:
- texture name
- source paths
- category
- real-world material reference
- vanilla visual identity to preserve
- intended PBR properties
- Substance graph/node strategy
- shared category rules
- export packing notes
- visual QA checklist
- manual review notes

Use or create docs under:
- docs/material_workflows/
- add a category file when needed
- keep docs practical and reusable

Category strategy:
- Wooden planks:
  directional grain, board/pixel masks, subtle plank height offsets, dry medium-high roughness, non-glossy finish, consistent graph across plank variants.
- Stone:
  cracks, chips, pores, mineral breakup, rough high-roughness surface, edge wear where appropriate.
- Ice:
  translucency/subsurface/scattering where supported, internal cracks/bubbles, smoother roughness variation, preserved Minecraft ice pattern.
- Metals:
  correct metalness/F0/smoothness behavior, scratches, worn edges, oxidation where material calls for it.
- Organic blocks:
  porous rough surfaces, soft height variation, color breakup, dirt/fiber detail.
- Glass/transparent materials:
  opacity/transmission decisions must be documented before export.
- Emissive materials:
  emissive channel behavior must be documented and packed intentionally.

LabPBR/export rules:
Final Java-style output should remain:
- <texture>.png = base color
- <texture>_n.png = LabPBR packed normal/AO/height support map
- <texture>_s.png = LabPBR packed smoothness/F0/material support map

Important:
- Do not treat generated <texture>_height.png as a shipped Minecraft texture.
- It is an authoring/intermediate map.
- Do not import source _n RGB as a normal map.
- Source _n red/green are LabPBR normal XY.
- Source _n blue is AO.
- Source _n alpha is height/displacement metadata.
- Authored height belongs in final _n alpha.
- AO can go in final _n blue.
- _s follows LabPBR/project convention unless project docs override it:
  red = perceptual smoothness
  green = F0/metal selection
  blue = porosity/subsurface
  alpha = emissive

Automation workflow:
1. Check git status.
2. Select the next category and a small high-quality batch.
3. Read existing category workflow docs.
4. Research vanilla texture identity and real material target.
5. Write/update material brief docs.
6. Create or rebuild editable .sbs graph(s).
7. Use category-consistent graph structure for similar textures.
8. Render previews with:
   .\tools\render_substance_workset.ps1 <texture_name>
9. Generate or inspect visual QA:
   - rendered output maps
   - channel statistics
   - comparison to source/upscaled base
   - contact sheets if available
   - obvious tiling/noise/contrast problems
10. Export working files to:
    work/texture_workset/<texture>/export/
11. Update docs/material_workflows/ with any repeatable technique or export decision.
12. Summarize:
    - textures processed
    - .sbs files created/changed
    - preview paths
    - export paths
    - quality concerns
    - manual review needed

Quality requirements:
- Strong visual quality over speed.
- Do not batch too many textures if quality may drop.
- Keep vanilla block identity readable at a glance.
- Avoid generic photoreal replacements.
- Avoid noisy PBR that destroys Minecraft pixel structure.
- Use 16x pixel regions as layout/support masks.
- Tune material response through normal, height, AO, smoothness/roughness, specular/F0, porosity/subsurface/emissive where appropriate.
- Similar textures in a category should use consistent graph logic and only differ by controlled parameters, masks, colors, and material-specific adjustments.

Current note:
oak_planks is a test and does not need to be preserved as the final plank workflow. It can be rebuilt when the wooden planks category is started properly.