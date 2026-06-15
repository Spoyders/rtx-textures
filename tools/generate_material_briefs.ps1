param(
    [string]$ManifestPath = "work\texture_workset\_manifest.csv",
    [string]$OutputRoot = "docs\material_briefs"
)

$ErrorActionPreference = "Stop"

function Get-MaterialCategory {
    param([string]$Slug, [string[]]$Materials)

    $text = (($Slug + " " + ($Materials -join " "))).ToLowerInvariant()

    if ($text -match "ice") { return "ice" }
    if ($text -match "glass|stained_glass|pane") { return "glass_transparent" }
    if ($text -match "coral|seagrass|short_grass|tall_grass|petals|poppy|flower|fern|leaves|azalea|mushroom|plant|sapling|vine|kelp|lily|cactus|sugar_cane|wheat|crop|sunflower|tulip|rose|peony|lilac|dandelion|cornflower|hay_bale") { return "organic_plant" }
    if ($text -match "glow|froglight|shroomlight|lantern|torch|campfire|lava|sea_lantern|redstone|end_rod|candle|magma_block|sea_pickle") { return "emissive" }
    if ($text -match "gold|iron|copper|diamond|emerald|amethyst|netherite|anvil|chain|bell|cauldron|rail|metal|lightning_rod|hopper|tripwire_hook") { return "metal_gem" }
    if ($text -match "planks") { return "wood_planks" }
    if ($text -match "log|wood|stem|hyphae|bamboo|barrel|beehive|bookshelf|chest|crafting_table|trapdoor|door|sign|scaffolding|ladder") { return "wood_structural" }
    if ($text -match "stone|andesite|diorite|granite|deepslate|blackstone|tuff|calcite|basalt|cobble|brick|slate|quartz|dripstone|obsidian|ore") { return "stone_rock" }
    if ($text -match "terracotta|glazed|clay|pot|ceramic") { return "ceramic_clay" }
    if ($text -match "dirt|grass|mud|gravel|sand|snow|moss|root|podzol|mycelium|nylium") { return "organic_ground" }
    if ($text -match "water") { return "fluid" }
    return "crafted_misc"
}

function Get-CategoryIntent {
    param([string]$Category)

    switch ($Category) {
        "wood_planks" {
            return @{
                Real = "Planed wood boards with visible directional grain, board seams, minor dents, and dry finish."
                Pbr = "Medium-high roughness, no metalness, subtle board height offsets, seam AO, restrained grain normal."
                Graph = "Reuse plank graph pattern: imported vanilla/upscaled base as layout, 16x Tile Generator masks, directional grain split, extracted LabPBR height, generated normal/AO, roughness remap."
                Rules = "Preserve plank bands and 16x pixel identity. Do not turn into a scanned floor material."
            }
        }
        "wood_structural" {
            return @{
                Real = "Wood, bark, cut timber, shelves, crates, and utility block joinery."
                Pbr = "Dry rough wood with stronger end-grain or bark relief where applicable; metalness remains zero except separate hardware masks."
                Graph = "Split by part masks when the texture has faces/hardware; combine vanilla pixel masks with directional grain, seam bevels, and localized wear."
                Rules = "Keep construction pattern readable; do not apply one plank graph blindly to logs, bark, shelves, or containers."
            }
        }
        "stone_rock" {
            return @{
                Real = "Rough stone, cut stone, mineral blocks, bricks, or natural rock."
                Pbr = "High roughness, non-metallic, chips/cracks/pores, mineral breakup, stronger AO in crevices."
                Graph = "Use vanilla pixels as stone-cell masks, add crack/chip height, pores, edge wear, HBAO from final height, and roughness variation from mineral masks."
                Rules = "Maintain block silhouette/pattern; cracks and chips should support vanilla shapes rather than overwrite them."
            }
        }
        "ice" {
            return @{
                Real = "Layered frozen water with cloudy depth, cracks, bubbles, and frosty surface variation."
                Pbr = "Smooth but varied roughness, non-metallic, translucent/transmission intent documented before export, subtle normal cracks."
                Graph = "Use pixel masks for cloudy regions, directional crack split, bubbles/frost, preserved vanilla ice pattern, and explicit transparency notes."
                Rules = "Avoid making ice look like plain glass or noisy stone."
            }
        }
        "glass_transparent" {
            return @{
                Real = "Tinted or clear glass with hard edges, controlled opacity, and smooth reflective response."
                Pbr = "Very low roughness where clean, non-metallic, opacity/transmission behavior must be decided before final export."
                Graph = "Document alpha/transmission first; use vanilla border/pane masks, subtle surface waviness, and clean channel packing."
                Rules = "Transparency decisions are part of the material, not a late export detail."
            }
        }
        "emissive" {
            return @{
                Real = "Light-emitting material, flame, powered redstone, glowing mineral, or lamp surface."
                Pbr = "Intentional emissive alpha/channel use, surface roughness documented separately from glow, metalness only where physically needed."
                Graph = "Build emissive mask from vanilla bright pixels, preserve readable glow pattern, add supporting normal/roughness only where the physical surface exists."
                Rules = "Do not let bloom/emissive erase the block's vanilla pattern."
            }
        }
        "metal_gem" {
            return @{
                Real = "Metal, worn metal hardware, crystal, gem, or metallic/mineral block."
                Pbr = "Correct metalness/F0 behavior, smoother worn edges, scratches, oxidation/tarnish when appropriate."
                Graph = "Separate metal, grime, edge wear, and non-metal masks; use scratch normals and roughness contrast rather than noisy base color."
                Rules = "Confirm LabPBR _s green/F0 or metal selection before final packing."
            }
        }
        "ceramic_clay" {
            return @{
                Real = "Fired clay, terracotta, glazed ceramic, pottery, or unfired clay."
                Pbr = "Clay is porous/high roughness; glazed ceramic has smoother colored glaze with edge wear and possible rough ceramic chips."
                Graph = "Use color regions as masks, add fine pores or glaze variation by category, preserve ornamental vanilla shapes."
                Rules = "Do not make glazed blocks uniformly mirror-like; keep Minecraft pattern recognition."
            }
        }
        "organic_ground" {
            return @{
                Real = "Dirt, grass, mud, gravel, snow, sand, moss, or layered ground material."
                Pbr = "Rough porous surface, soft height variation, clumps/grains/fibers, stronger AO in recesses."
                Graph = "Use vanilla pixel regions as clump masks, add pores/grains/fibers, slope/height breakup, and restrained color variation."
                Rules = "Avoid generic noise that hides the original 16x layout."
            }
        }
        "organic_plant" {
            return @{
                Real = "Leaves, flowers, coral, mushrooms, foliage, stems, or other soft organic material."
                Pbr = "Usually non-metallic, rough to semi-waxy, thin-surface/subsurface or porosity notes where useful."
                Graph = "Preserve cutout/alpha silhouette where present; use color-region masks, fine veins/fibers/coral pores, and low-amplitude normals."
                Rules = "Alpha/cutout behavior must remain compatible with the source texture."
            }
        }
        "fluid" {
            return @{
                Real = "Animated or still fluid surface."
                Pbr = "Transmission/opacity/refraction/smoothness decisions must be documented before authoring."
                Graph = "Treat atlas/animation dimensions carefully; document frame layout, flow direction, and packed output behavior."
                Rules = "Do not process fluid atlases as ordinary square block textures without checking frame layout."
            }
        }
        default {
            return @{
                Real = "Crafted or mixed material block. Research required before authoring."
                Pbr = "Determine material splits first; avoid one-size-fits-all PBR response."
                Graph = "Create masks for each visible material region, then apply category-specific subgraphs."
                Rules = "Document material splits before building a Substance graph."
            }
        }
    }
}

function Format-Title {
    param([string]$Slug)
    return (($Slug -split "_") | ForEach-Object {
        if ($_.Length -eq 0) { $_ } else { $_.Substring(0,1).ToUpperInvariant() + $_.Substring(1) }
    }) -join " "
}

if (-not (Test-Path -LiteralPath $ManifestPath)) {
    throw "Manifest not found: $ManifestPath"
}

$rows = Import-Csv -LiteralPath $ManifestPath
$textureRoot = Join-Path $OutputRoot "textures"
New-Item -ItemType Directory -Force -Path $OutputRoot, $textureRoot | Out-Null

$template = @"
# Material Brief Template

Status values:
- `scaffold`: generated from the workset manifest; not researched or approved.
- `researched`: vanilla identity and real material references have been checked.
- `graph_planned`: graph strategy is specific enough to build.
- `authored`: editable `.sbs` exists and renders.
- `reviewed`: visual QA/manual review has approved the texture for export.

Required sections:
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
"@
Set-Content -LiteralPath (Join-Path $OutputRoot "_template.md") -Value $template -Encoding UTF8

$categoryGroups = @{}
$generated = @()

foreach ($group in ($rows | Group-Object slug | Sort-Object Name)) {
    $slug = $group.Name
    $materials = @($group.Group | ForEach-Object { $_.matched_material })
    $category = Get-MaterialCategory -Slug $slug -Materials $materials
    $intent = Get-CategoryIntent -Category $category
    if (-not $categoryGroups.ContainsKey($category)) { $categoryGroups[$category] = @() }
    $categoryGroups[$category] += $slug

    $title = Format-Title -Slug $slug
    $taskNames = (($group.Group | ForEach-Object { $_.task_name } | Sort-Object -Unique) -join ", ")
    $areaCount = (($group.Group | ForEach-Object { $_.area_count } | Sort-Object -Unique) -join ", ")

    $sourceRows = foreach ($row in ($group.Group | Sort-Object matched_material)) {
        $copied = (($row.copied_files -split ";") -join "<br>")
        "| ``$($row.matched_material)`` | ``$copied`` |"
    }

    $content = @"
# $title

Status: ``scaffold``

## Texture

- Workset slug: ``$slug``
- Spreadsheet task name(s): $taskNames
- Spreadsheet area count: $areaCount
- Category: ``$category``

## Source Paths

| Matched material | Source files copied into workset |
| --- | --- |
$($sourceRows -join "`n")

Expected workset paths:
- ``work/texture_workset/$slug/source_16/``
- ``work/texture_workset/$slug/upscaled_1024/``
- ``work/texture_workset/$slug/substance/``
- ``work/texture_workset/$slug/preview/sat/render/``
- ``work/texture_workset/$slug/export/``

## Real-World Material Reference

$($intent.Real)

Research before authoring:
- Confirm the closest real material target for each visible region.
- Collect 2-4 reference observations: grain/crack/pore scale, edge wear, roughness, translucency, metal/glass/emissive behavior where applicable.
- Record any material split that should become a mask in Substance Designer.

## Vanilla Visual Identity To Preserve

- Preserve the vanilla Minecraft 16x layout and recognizable silhouette/pattern for ``$slug``.
- Use the source pixels as structural masks, not disposable source noise.
- Keep color family and high-level contrast close enough that the block reads correctly at a glance.
- For multi-material textures, preserve each named source material listed above.

## Intended PBR Properties

$($intent.Pbr)

Baseline LabPBR/export intent:
- Non-metal materials keep metalness/F0 conservative unless the category calls for metal or gem response.
- Authored height is an intermediate/packing source, not a shipped standalone Minecraft texture.
- AO should come from final height/relief where possible, not arbitrary color darkening.

## Substance Graph / Node Strategy

$($intent.Graph)

Setup guidance:
- Start from imported 1024x base color and generated ``_height.png`` where available.
- Use 16x-aligned masks to preserve Minecraft pixel regions.
- Generate final normals from authored height rather than importing source LabPBR ``_n`` as an ordinary RGB normal.
- Keep graph groups named by function: ``Input Reference``, ``Masks``, ``Material Detail``, ``Height/Normal/AO``, ``PBR Outputs``.

## Shared Category Rules

$($intent.Rules)

Category docs to check before authoring:
- ``docs/material_workflows/README.md``
- ``docs/material_workflows/substance_node_tips.md``
- ``docs/material_workflows/normal_to_height.md``
- Category-specific file in ``docs/material_workflows/`` when present or created.

## Export Packing Notes

Final Java-style output should remain:
- ``<texture>.png`` = base color
- ``<texture>_n.png`` = LabPBR packed normal/AO/height support map
- ``<texture>_s.png`` = LabPBR packed smoothness/F0/material support map

LabPBR/project convention:
- ``_n`` red/green = normal XY
- ``_n`` blue = AO
- ``_n`` alpha = authored height/displacement metadata
- ``_s`` red = perceptual smoothness
- ``_s`` green = F0/metal selection
- ``_s`` blue = porosity/subsurface
- ``_s`` alpha = emissive

Do not ship generated ``<texture>_height.png`` as a standalone resource-pack texture unless a later runtime explicitly requires it.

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
"@

    $path = Join-Path $textureRoot "$slug.md"
    Set-Content -LiteralPath $path -Value $content -Encoding UTF8
    $generated += [pscustomobject]@{
        slug = $slug
        category = $category
        material_count = $group.Count
        path = $path.Replace("\", "/")
    }
}

$categoryLines = foreach ($category in ($categoryGroups.Keys | Sort-Object)) {
    $slugs = $categoryGroups[$category] | Sort-Object
    "## $category`n`n" + (($slugs | ForEach-Object { "- ``$_``" }) -join "`n")
}

$rules = @"
# Material Brief Category Rules

These rules are documentation scaffolds for the current workset. They do not replace texture-specific research before authoring.

$($categoryLines -join "`n`n")
"@
Set-Content -LiteralPath (Join-Path $OutputRoot "_category_rules.md") -Value $rules -Encoding UTF8

$indexRows = foreach ($item in ($generated | Sort-Object category, slug)) {
    "| ``$($item.slug)`` | ``$($item.category)`` | $($item.material_count) | [$($item.slug)](textures/$($item.slug).md) |"
}

$readme = @"
# Material Briefs

This folder contains one scaffold material brief per workset slug from ``work/texture_workset/_manifest.csv``.

Generated scope:
- Manifest rows: $($rows.Count)
- Workset texture briefs: $($generated.Count)
- Multi-material briefs: $(($generated | Where-Object { $_.material_count -gt 1 }).Count)

Important:
- These files are setup/framework documents only.
- ``Status: scaffold`` means vanilla research, real-material research, graph planning, preview rendering, and export QA have not been completed.
- Future authoring sessions should update the relevant brief as the texture moves through research, graph planning, Substance authoring, preview, export, and manual review.

Supporting files:
- ``_template.md`` - required sections and status meanings.
- ``_category_rules.md`` - generated category grouping and shared rules.

## Texture Index

| Texture | Category | Material rows | Brief |
| --- | --- | ---: | --- |
$($indexRows -join "`n")
"@
Set-Content -LiteralPath (Join-Path $OutputRoot "README.md") -Value $readme -Encoding UTF8

$generated | Sort-Object category, slug | Export-Csv -LiteralPath (Join-Path $OutputRoot "_index.csv") -NoTypeInformation -Encoding UTF8

Write-Output "Generated $($generated.Count) material brief files in $textureRoot"
Write-Output "Index: $(Join-Path $OutputRoot 'README.md')"
Write-Output "Category rules: $(Join-Path $OutputRoot '_category_rules.md')"
