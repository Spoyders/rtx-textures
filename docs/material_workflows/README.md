# Material Workflow Library

Reusable Substance Designer workflows for Minecraft RTX texture categories.

Use this folder for notes that should survive across sessions:
- Shared Substance Designer node tricks.
- Category workflows for materials that can reuse one graph pattern.
- Export and review notes learned during production.

Current files:
- `substance_node_tips.md` - reusable Substance Designer node patterns.
- `normal_to_height.md` - Java PBR normal-map interpretation and blocky height recovery workflow.
- `wood_planks.md` - oak and other plank-family workflows.
- `ice.md` - ice, packed ice, and blue ice workflow notes.
- `../material_briefs/` - generated scaffold material briefs for every current workset texture.
- `../oak_planks_fresh_session_prompt.md` - handoff prompt for continuing the current oak planks Substance graph.

## Material Brief Framework

Use `docs/material_briefs/README.md` as the index for texture-specific setup
documents. Each `docs/material_briefs/textures/<slug>.md` file starts as
`Status: scaffold` and should be updated as the texture moves through research,
graph planning, Substance authoring, preview, export, and manual review.

The scaffold files are generated from `work/texture_workset/_manifest.csv` with:

```powershell
.\tools\generate_material_briefs.ps1
```

Do not treat scaffold category assignments as final art direction. They are
starting points for planning; each texture still needs vanilla reference checks,
real material reference notes, and category-specific graph decisions before
authoring.

When a workflow proves useful on one block, move it here before applying it to a full family.

## Capture Rule

Every session should update this folder automatically when it finds a repeatable workflow. The user should not need to ask for it.

Document:
- useful Substance Designer node setups
- material-family graph structures
- reusable masks or channel-packing decisions
- export settings
- lessons from in-engine review

Do not over-document one-off experiments. Capture patterns that can help with multiple blocks or future sessions.
