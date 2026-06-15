# Ice Workflow

## Applies To

Primary family:
- `ice`
- `packed_ice`
- `blue_ice`

These share one graph structure (`tools/build_ice_sbs.py`) and differ only by
parameters: tint comes from the vanilla bitmap, the rest is cloud contrast, crack
density/depth, bubble density, frost amount, roughness band, and subsurface floor.

## Core Intent

Ice should feel translucent, layered, and cold while preserving vanilla
readability. Enhance: cloudy internal depth, directional cracks, trapped bubbles,
subtle frost, roughness contrast between cloudy and clearer regions, and small
normal detail that catches RTX light. Avoid too noisy or too glass-like — Minecraft
ice still needs a blocky vanilla read.

## Two Findings That Make Ice Different From Planks

1. **The source `_height.png` is useless for ice.** The LabPBR `_n` alpha (our
   usual blocky height guide) is **flat 255** for all three ice textures — it
   encodes no relief. So height/normal must be built **entirely procedurally**;
   there is no source height to threshold (unlike planks, which threshold a
   236/255 seam map). `build_ice_sbs.py` does not even import `_height.png`.
2. **The vanilla read is a noise-like blue mottle, not a banded layout.** Identity
   = the per-pixel blue mottle (measured: R/G vary ±10–15, B nearly constant ~253)
   plus a faint diagonal clear vein. We preserve it by passing the vanilla bitmap
   straight to `base_color` (no procedural colour added) and authoring all detail
   at low amplitude so the mottle still dominates at a glance.

## Depth Is Not Just Relief

Ice needs internal depth/translucency, which the surface normal cannot carry.
It lives in three places:
- a low-frequency **cloudy depth** field (`clouds_2`) → gentle height swell, AO,
  roughness contrast, and a dedicated `subsurface` graph output;
- **base-color alpha** (regular ice) for see-through translucency;
- **LabPBR `_s` subsurface scattering** (packed + blue ice) driven spatially by
  the `subsurface` output.

Keep the surface **near-flat**: large `height_to_normal` `surface_size`
(300–420), low cloud→height opacity (~0.04–0.07). The normal should read as flat
glossy ice with thin fracture flecks and sparse bubble dimples, not stucco.

## Graph Structure (CLI-generated — `tools/build_ice_sbs.py`)

CLI-only; no Substance Designer GUI, no pysbs. The builder writes `.sbs` XML
directly with the proven node grammar (same as `build_plank_sbs.py`), then
`tools/render_substance_workset.ps1 <tex>` cooks + renders, and
`tools/pack_labpbr_export.py` packs the export.

Library nodes used (all confirmed in the install's `resources/packages`):
- `clouds_2` (zero-input generator, output `Clouds_2`) — cloudy depth field.
- `directional_noise_1` (output `output`; params `scale`/`angle`/`angle_random`)
  — diagonal cracks, `Levels`-isolated to thin veins, then `Blur HQ` so grooves
  are rounded incisions, not 1px speckle.
- `bnw_spots_1` (output `output`; int `scale`) — `Levels`-thresholded to sparse
  small dots = trapped bubbles.
- `fractal_sum_2` (output `Fractal_Sum_2`) — fine frost grain (blurred).
- `blur_hq_grayscale`, `height_to_normal_world_units_2` (normal_format=0 =
  DirectX/Y-), `hbao` — same proven nodes as planks.
- built-ins: `bitmap`, `uniform`, `levels`, `blend`.

Map assembly:
- **Height**: `Uniform(0.5)` → blend cloud (low op) → blend `Uniform(crack_depth)`
  through the blurred crack mask (grooves) → blend `Uniform(bubble_h)` through the
  bubble mask (dimples) → blend frost at tiny op. All low amplitude.
- **Normal / AO**: from the combined height (`height_to_normal_world_units`,
  `hbao`).
- **Roughness**: `Levels(cloud → [rough_clear, rough_cloudy])` (cloudier = rougher)
  + small frost accent + small crack accent.
- **Subsurface**: `Levels(cloud → [sss_lo, 1])` grayscale → `subsurface` output.
- **Base color**: vanilla bitmap, untouched. **Metalness**: `Uniform(0)`.

**GOTCHA (same as planks):** set the graph base parameter `outputsize` to
`10 10` or procedural generators cook at 256 instead of 1024.

Every `Blend` uses an opacity input (real mask or `Uniform` flat mask) — the only
Blend grammar proven to cook.

## Transparency / Transmission / Subsurface Packing Decision (resolved 2026-06-15)

This was the open ice-specific decision. It is **derived from the vanilla source**
(measured), not invented, and is reversible by re-running the packer:

| Texture | base alpha | `_s` blue | how depth reads |
| --- | --- | --- | --- |
| `ice` | **190** (vanilla; translucent block) | 0 (porosity, vanilla) | see-through alpha |
| `packed_ice` | 255 (opaque) | **SSS** from cloud (230–255) | subsurface scattering |
| `blue_ice` | 255 (opaque) | **SSS** from cloud (242–255) | subsurface scattering |

LabPBR `_s` blue: `0–64` = porosity, `65–255` = subsurface scattering (`65` = none).
Regular ice keeps vanilla's translucent alpha and carries no SSS (avoids
double-counting translucency); packed/blue ice are opaque solids whose internal
depth is LabPBR subsurface, spatially driven by the `subsurface` output instead of
vanilla's flat 255.

`_n` = RG normal XY (DirectX/Y-), B = AO, A = height. `_s` = R smoothness
(1−roughness), G dielectric F0 (`5`–`6`, ice IOR ≈ 1.31), B porosity/SSS as above,
A emissive `255` (none). Do not ship a standalone `_height.png`.

## Per-Variant Parameters (v1, authored & rendered at 1024)

Defaults in `build_ice_sbs.py` are tuned for `ice`. Variants override:

| Texture | cloud lo/hi | cloud→h | crack scale/iso-lo/depth/rough | bubble scale/iso-lo | frost h-op/rough | rough clear/cloudy | sss-lo | h2n surface | smoothness (exported) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `ice` | 0.30 / 0.85 | 0.05 | 3 / 0.70 / 0.38 / 0.30 | 10 / 0.74 | 0.02 / 0.40 | 0.10 / 0.32 | 0.45 | 350 | 190 |
| `packed_ice` | 0.22 / 0.92 | 0.07 | 4 / 0.60 / 0.30 / 0.45 | 13 / 0.70 | 0.03 / 0.55 | 0.16 / 0.46 | 0.55 | 300 | 162 (roughest) |
| `blue_ice` | 0.30 / 0.80 | 0.04 | 3 / 0.76 / 0.42 / 0.18 | 9 / 0.80 | 0.012 / 0.22 | 0.06 / 0.20 | 0.70 | 420 | 213 (smoothest) |

Read targets: `ice` = clearest/lightest, near-flat, faint fracture; `packed_ice`
= cloudy compression, more fracture + strongest roughness contrast; `blue_ice`
= smoothest/glassiest, densest internal cloud, minimal surface relief.

## Regenerate / Render / Export

```powershell
python tools/build_ice_sbs.py ice
.\tools\render_substance_workset.ps1 ice
python tools/pack_labpbr_export.py ice --keep-base-alpha --sss-mode none --f0 5

python tools/build_ice_sbs.py packed_ice --cloud-lo 0.22 --cloud-hi 0.92 --cloud-h-op 0.07 --crack-scale 4 --crack-iso-lo 0.60 --crack-iso-hi 0.80 --crack-depth 0.30 --crack-rough 0.45 --bubble-scale 13 --bubble-iso-lo 0.70 --frost-h-op 0.03 --frost-rough 0.55 --rough-clear 0.16 --rough-cloudy 0.46 --sss-lo 0.55 --h2n-surface 300
.\tools\render_substance_workset.ps1 packed_ice
python tools/pack_labpbr_export.py packed_ice --sss-mode mask --sss-blue-lo 200 --f0 5

python tools/build_ice_sbs.py blue_ice --cloud-lo 0.30 --cloud-hi 0.80 --cloud-h-op 0.04 --crack-scale 3 --crack-iso-lo 0.76 --crack-iso-hi 0.86 --crack-depth 0.42 --crack-rough 0.18 --bubble-scale 9 --bubble-iso-lo 0.80 --frost-h-op 0.012 --frost-rough 0.22 --rough-clear 0.06 --rough-cloudy 0.20 --sss-lo 0.70 --h2n-surface 420
.\tools\render_substance_workset.ps1 blue_ice
python tools/pack_labpbr_export.py blue_ice --sss-mode mask --sss-blue-lo 215 --f0 6
```

## Open / Deferred

- AO from HBAO is slightly salt-and-pepper from bubble/crack pits; low impact at
  block distance but could be softened with a small blur on the AO branch.
- Cracks read as fine fracture flecks, not bold connected veins (directional noise
  fragments under thresholding). Fine for `ice`/`blue_ice`; if `packed_ice` wants
  bolder fracture, a dedicated crack generator (`cracks_weathering`) is the next
  step — not wired in v1 to keep the cook surface small.
- In-engine review (translucency + SSS under an RTX/LabPBR shader) still pending;
  alpha 190 and SSS floors may need a pass once viewed in a real pack.

Author at 1024x1024. Downscale only after in-engine review or if the pack budget
requires it.
