#!/usr/bin/env python3
"""
pack_labpbr_export.py - Pack rendered Substance preview maps into LabPBR-style
Java resource-pack outputs for a texture.

Reads:  work/texture_workset/<tex>/preview/sat/render/{base_color,normal,ambient_occlusion,height,specular_roughness}.png
Writes: work/texture_workset/<tex>/export/
  <tex>.png    = base color (copy)
  <tex>_n.png  = LabPBR normal: R,G = normal XY (DirectX/Y-), B = AO, A = height
  <tex>_s.png  = LabPBR specular: R = perceptual smoothness (1-roughness), G = F0/metal,
                 B = porosity, A = emissive (255 = none)

NOTE: Final channel packing for this project is still an open decision
(see CONTEXT.md "Open Decisions"). These choices follow the documented LabPBR
convention in docs/automated_setup_prompt.md and are clearly reversible by
re-running this packer once packing is confirmed.

ICE TRANSPARENCY/TRANSMISSION DECISION (resolved 2026-06-15, vanilla-derived):
The vanilla source dictates how each ice block reads, so we preserve it instead
of inventing transparency:
  * regular `ice`  : vanilla base-color alpha = 190 (a TRANSLUCENT block) and
                     vanilla `_s` blue = 0. Translucency is carried by base-color
                     alpha; subsurface stays off.   -> --keep-base-alpha --sss-mode none
  * `packed_ice` / `blue_ice` : vanilla is OPAQUE (alpha 255) and vanilla `_s`
                     blue = 255 (max subsurface scattering). Internal depth is
                     carried by LabPBR subsurface, spatially driven by the graph's
                     `subsurface` (cloudiness) output.   -> --sss-mode mask
LabPBR `_s` blue: 0-64 = porosity, 65-255 = subsurface scattering (65 = none).
All choices are reversible by re-running this packer.
"""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[1]


def L(p):
    return np.array(Image.open(p).convert("L"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("texture")
    ap.add_argument("--f0", type=int, default=10, help="LabPBR _s green dielectric F0 (0-229)")
    ap.add_argument("--keep-base-alpha", action="store_true",
                    help="preserve rendered base_color alpha (translucent blocks, e.g. ice=190)")
    ap.add_argument("--sss-mode", choices=["none", "mask"], default="none",
                    help="'mask' packs render/subsurface.png into _s blue as LabPBR SSS")
    ap.add_argument("--sss-blue-lo", type=int, default=180,
                    help="_s blue SSS floor (>=65) when --sss-mode mask; cloudier pixels -> higher")
    args = ap.parse_args()
    tex = args.texture
    root = REPO / "work" / "texture_workset" / tex
    rnd = root / "preview" / "sat" / "render"
    exp = root / "export"
    exp.mkdir(parents=True, exist_ok=True)

    normal = Image.open(rnd / "normal.png").convert("RGB")
    ao = L(rnd / "ambient_occlusion.png")
    height = L(rnd / "height.png")
    rough = L(rnd / "specular_roughness.png")
    h, w = ao.shape

    # base color (optionally preserve alpha for translucent blocks like vanilla ice)
    if args.keep_base_alpha:
        base = Image.open(rnd / "base_color.png").convert("RGBA")
        a = np.array(base)[:, :, 3]
        print(f"  base alpha preserved: range {a.min()}-{a.max()}")
    else:
        base = Image.open(rnd / "base_color.png").convert("RGB")
    base.save(exp / f"{tex}.png")

    # _n : RG = normal XY (DirectX/Y- as authored with normal_format=0), B = AO, A = height
    nrm = np.array(normal)
    n_out = np.dstack([nrm[:, :, 0], nrm[:, :, 1], ao, height]).astype(np.uint8)
    Image.fromarray(n_out).save(exp / f"{tex}_n.png")

    # _s : R = perceptual smoothness (1-roughness), G = F0, B = porosity/SSS, A = emissive none(255)
    smooth = (255 - rough).astype(np.uint8)
    f0 = np.full((h, w), args.f0, np.uint8)
    if args.sss_mode == "mask":
        raw = L(rnd / "subsurface.png").astype(np.float32) / 255.0
        lo = max(65, args.sss_blue_lo)
        blue = (lo + (255 - lo) * raw).clip(lo, 255).astype(np.uint8)  # SSS, cloudier=higher
        print(f"  _s blue = subsurface SSS, range {blue.min()}-{blue.max()}")
    else:
        blue = np.zeros((h, w), np.uint8)  # porosity 0 (vanilla ice)
    emis = np.full((h, w), 255, np.uint8)
    s_out = np.dstack([smooth, f0, blue, emis]).astype(np.uint8)
    Image.fromarray(s_out).save(exp / f"{tex}_s.png")

    print(f"{tex}: exported {tex}.png, {tex}_n.png, {tex}_s.png -> {exp}")


if __name__ == "__main__":
    main()
