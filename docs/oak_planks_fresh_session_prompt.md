# Oak Planks Fresh Session Prompt

Use this prompt to continue the current Substance Designer oak planks workflow from the known-good state.

```text
We are working in C:\Users\koenp\Desktop\RTX-textures on a Minecraft Java RTX/PBR texture project. If older context mentions C:\Users\koenp\Desktop\RTX, use RTX-textures as the active workspace.

First read:
- CONTEXT.md
- docs/MC_RTX_image_analysis.md
- docs/material_workflows/README.md
- docs/material_workflows/substance_node_tips.md
- docs/material_workflows/normal_to_height.md
- docs/material_workflows/wood_planks.md
- docs/oak_planks_substance_plan.md

Also account for the reread of references/MC_RTX.pdf:
- Preserve original texture intent and player recognition.
- Use Minecraft pixels as structural support for PBR surfaces.
- Combine blocky pixel extrusion with realistic material detail.
- Add all useful PBR layers: normal, height/parallax source, AO, specular/smoothness, roughness/material variation.
- Tune final PBR contrast in-engine, not only in flat previews.
- Ignore the PDF's 128/256 texture-size restriction for this project; use 1024x1024 authoring where useful, while preserving the vanilla 16x pixel identity.

Current oak_planks Substance graph state:
- Graph name: oak_planks.
- Outputs present: base_color, metalness, specular roughness, height, normal, ambient occlusion.
- Imported bitmaps:
  - work/texture_workset/oak_planks/upscaled_1024/block/oak_planks.png
  - work/texture_workset/oak_planks/upscaled_1024/block/oak_planks_n.png
  - work/texture_workset/oak_planks/upscaled_1024/block/oak_planks_s.png
  - work/texture_workset/oak_planks/upscaled_1024/block/oak_planks_height.png
- oak_planks.png is connected to base_color.
- Random Pixel Grain Split exists and works:
  - Tile Generator Grayscale
  - 16 x 16
  - Pattern > Pattern Specific = 0
  - Luminance Random = 1
  - Histogram Scan around 0.50
  - one directional grain branch plus Transformation 2D rotated 90 degrees
  - Blend using the 50% pixel mask
- Random Pixel Grain Split is no longer hooked directly to ambient occlusion as a preview/test.
- Random Pixel Grain Split now feeds a Levels remap at about 0.65-0.82 and drives specular roughness as controlled dry-oak material variation.
- Ambient occlusion is driven by HBAO from the tuned oak_planks_height branch.
- The old Height - Seam Grooves branch from base-color seam extraction looked bad and should be discarded.
- oak_planks_height.png was generated from the Java LabPBR _n alpha channel using tools/normal_to_height_workset.py.
- oak_planks_height.png -> Levels -> height output.
- oak_planks_height.png -> Height to Normal / Normal From Height -> normal output.

Important export interpretation:
- Do not treat oak_planks_height.png as a separate final Minecraft texture.
- It is an authoring/intermediate map.
- Final resource-pack export should remain Java/LabPBR-style:
  - oak_planks.png = base color
  - oak_planks_n.png = packed normal/AO/height support map
  - oak_planks_s.png = packed specular/smoothness/material support map
- For LabPBR, the authored height should go into _n alpha, and AO can go into _n blue.
- The source _n RGB should not be imported as an ordinary Substance normal because this pack is LabPBR: red/green are normal XY, blue is AO, alpha is height.

Task:
Continue the oak_planks Substance workflow from the current state. Work in small, detailed steps. Do not jump ahead.

Next goals:
1. Verify the extracted oak_planks_height base reads correctly in the 3D preview now that AO and normal both come from height.
2. Add subtle directional grain to height only after the extracted oak_planks_height base reads correctly.
3. Add subtle base-color grain/color variation while preserving vanilla 16x pixel identity.
4. Refine the roughness branch if needed after preview:
   - dry wood should remain medium-high roughness
   - grain can have stronger roughness variation than base-color variation
   - avoid glossy planks
5. Build or plan final LabPBR packing:
   - final base color output
   - final _n packing with normal XY, AO blue, height alpha
   - final _s packing according to LabPBR/project convention
6. Keep the graph reusable for other plank variants.

Before finishing, update relevant .md files under docs/material_workflows/ if any new repeatable technique or export decision is discovered.
```
