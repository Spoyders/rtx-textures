# Ice Workflow

## Applies To

Primary family:
- `ice`
- `packed_ice`
- `blue_ice`

These can share a graph structure with different tint, opacity/readability, internal crack density, and roughness/transmission feel.

## Core Intent

Ice should feel translucent, layered, and cold while preserving vanilla readability.

Enhance:
- cloudy internal depth
- directional cracks
- trapped bubbles
- subtle frost/noise
- roughness contrast between cloudy and clearer regions
- small normal detail that catches RTX lighting

Avoid making the texture too noisy or too glass-like. Minecraft ice still needs a blocky vanilla read.

## Shared Graph Strategy

Recommended graph groups:
- `Input Reference`
- `Pixel Masks`
- `Cloudy Depth`
- `Crack Direction Split`
- `Bubbles and Frost`
- `Edge/Region Variation`
- `PBR Outputs`

## Tile Generator Grayscale Use

Use `Tile Generator Grayscale` at `16 x 16` to drive varied regions:
- Half the pixels get horizontal crack/frost bias.
- Half get vertical crack/frost bias.
- A second lower-threshold mask can add rare brighter/cloudier pixels.

Set `Pattern > Pattern Specific` to `0` for no stroke/gap and `Luminance Random` to `1`, then use `Histogram Scan` to isolate the desired percentage of original Minecraft pixels.

For `blue_ice`, keep the material smoother and denser.
For `packed_ice`, emphasize cloudy compression and fracture.
For regular `ice`, keep the lightest/clearest read.

## Export

Until final packing is confirmed, export inherited Java-style names:
- `<texture>.png`
- `<texture>_n.png`
- `<texture>_s.png`

Author at 1024x1024. Downscale only after in-engine review or if final pack budget requires it.
