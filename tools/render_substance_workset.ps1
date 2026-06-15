param(
    [Parameter(Mandatory = $true, Position = 0)]
    [string]$TextureName,

    [string]$GraphName,

    [string]$DesignerToolsPath = "C:\Program Files\Adobe\Adobe Substance 3D Designer",

    [switch]$OpenGraph
)

$ErrorActionPreference = "Stop"

$repoRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path
$textureRoot = Join-Path $repoRoot "work\texture_workset\$TextureName"

if (-not $GraphName) {
    $GraphName = $TextureName
}

$sbsPath = Join-Path $textureRoot "substance\$GraphName.sbs"
$previewRoot = Join-Path $textureRoot "preview\sat"
$cookedRoot = Join-Path $previewRoot "cooked"
$renderRoot = Join-Path $previewRoot "render"
$editNote = Join-Path $previewRoot "EDIT_THIS_GRAPH.md"

if (-not (Test-Path -LiteralPath $sbsPath)) {
    throw "Editable .sbs not found: $sbsPath"
}

$sbscooker = (Get-Command "sbscooker.exe" -ErrorAction SilentlyContinue).Source
$sbsrender = (Get-Command "sbsrender.exe" -ErrorAction SilentlyContinue).Source

if (-not $sbscooker) {
    $candidate = Join-Path $DesignerToolsPath "sbscooker.exe"
    if (Test-Path -LiteralPath $candidate) {
        $sbscooker = $candidate
    }
}

if (-not $sbsrender) {
    $candidate = Join-Path $DesignerToolsPath "sbsrender.exe"
    if (Test-Path -LiteralPath $candidate) {
        $sbsrender = $candidate
    }
}

if (-not $sbscooker) {
    throw "sbscooker.exe not found on PATH or at $DesignerToolsPath"
}

if (-not $sbsrender) {
    throw "sbsrender.exe not found on PATH or at $DesignerToolsPath"
}

New-Item -ItemType Directory -Force -Path $cookedRoot, $renderRoot | Out-Null

$note = @"
# Editable Substance Graph

Edit this file in Substance Designer:

$sbsPath

The `.sbsar` files in `cooked/` are generated runtime artifacts. They are useful
for rendering previews, but they do not expose the editable node graph.

Preview render folder:

$renderRoot

Regenerate previews from the editable graph with:

.\tools\render_substance_workset.ps1 $TextureName
"@

Set-Content -LiteralPath $editNote -Value $note -Encoding UTF8

& $sbscooker --inputs $sbsPath --output-path $cookedRoot --quiet
if ($LASTEXITCODE -ne 0) {
    throw "sbscooker failed with exit code $LASTEXITCODE"
}

$sbsarPath = Join-Path $cookedRoot "$GraphName.sbsar"
if (-not (Test-Path -LiteralPath $sbsarPath)) {
    throw "Expected cooked .sbsar was not created: $sbsarPath"
}

& $sbsrender render `
    --input $sbsarPath `
    --output-path $renderRoot `
    --output-name "{outputNodeName}" `
    --output-format png `
    --output-bit-depth 8 `
    --no-report

if ($LASTEXITCODE -ne 0) {
    throw "sbsrender failed with exit code $LASTEXITCODE"
}

if ($OpenGraph) {
    Start-Process -FilePath $sbsPath
}

Write-Output "Editable graph: $sbsPath"
Write-Output "Cooked artifact: $sbsarPath"
Write-Output "Rendered previews: $renderRoot"
Write-Output "Edit note: $editNote"
