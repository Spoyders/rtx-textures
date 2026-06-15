#!/usr/bin/env python3
"""
build_plank_sbs.py - Parametric Substance .sbs generator for the wood-planks category.

CLI-only workflow (no pysbs/SAT). This writes a Substance Designer .sbs XML file
directly, modelled on the proven node grammar of the original GUI-authored
oak_planks.sbs. Cook + render it with tools/render_substance_workset.ps1.

Graph shape (shared across all plank variants, differs only by parameters):

  Input Reference
    base   = bitmap  upscaled_1024/<tex>.png        -> base_color
    height = bitmap  upscaled_1024/<tex>_height.png  (LabPBR alpha; seams 236, faces 255)
  Seam / Pixel Masks
    seam_iso  = Levels(height)  -> seams=1, planks=0  (clean threshold of the 2 source values)
    seam_blur = Blur HQ(seam_iso) -> bevelled shoulders, not vertical cliffs
  Directional Wood Grain
    grain     = Directional Noise (long horizontal grain)
    grain_c   = Levels(grain)    -> contrast around 0.5
  Height / Normal / AO
    plank_hi  = Uniform(plank_height)
    seam_lo   = Uniform(seam_height)
    h_groove  = Blend(seam_lo over plank_hi, mask=seam_blur)   -> graded bevelled seams
    h_final   = Blend(grain over h_groove, mask=Uniform(grain_height_op)) -> + subtle grain
                                                                  -> height
    normal    = Height To Normal World Units(h_final)           -> normal
    ao        = HBAO(h_final)                                   -> ambient_occlusion
  Roughness / Smoothness
    r_grain   = Levels(grain_c) remapped to [rough_lo, rough_hi]
    r_seam    = Uniform(rough_seam)
    r_final   = Blend(r_seam over r_grain, mask=seam_blur)      -> specular_roughness
  Metalness
    metal     = Uniform(0)                                      -> base_metalness

Every Blend uses an *opacity input* (a real mask, or a Uniform constant used as a
flat mask) so we only rely on the empty-parameter Blend grammar that the original
oak graph proved cooks correctly.
"""

import argparse
import shutil
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

# Library dependencies reused verbatim from the proven oak_planks.sbs (filename + uid).
DEPS = [
    ("sbs://hbao_2.sbs", 1297162667),
    ("sbs://height_to_normal_world_units.sbs", 1573560753),
    ("?himself", 1573557647),
    ("sbs://noise_directional_noise_1_v2.sbs", 1573565996),
    ("sbs://blur_hq.sbs", 1573568250),
]
DEP_HBAO = 1297162667
DEP_H2N = 1573560753
DEP_SELF = 1573557647
DEP_DIRNOISE = 1573565996
DEP_BLUR = 1573568250

# Graph outputs: (identifier, label, [usages], channels_attr_or_None)
OUTPUTS = [
    ("base_color", "Base color", [("baseColor",)], None),
    ("base_metalness", "Metalness", [("metalness",), ("metallic",)], "2"),
    ("specular_roughness", "Specular roughness", [("specularRoughness",), ("roughness",)], "2"),
    ("height", "Height", [("height",)], "2"),
    ("normal", "Normal", [("normal",)], None),
    ("ambient_occlusion", "Ambient occlusion", [("ambientOcclusion",)], "2"),
]


class UID:
    def __init__(self, start=1000000000):
        self.n = start

    def __call__(self):
        self.n += 1
        return self.n


def f4(v):
    return f"{v} {v} {v} 1"


def f4r(v):
    """levels range value (alpha 0)"""
    return f"{v} {v} {v} 0"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("texture")
    ap.add_argument("--plank-height", type=float, default=0.78)
    ap.add_argument("--seam-height", type=float, default=0.42)
    ap.add_argument("--seam-blur", type=float, default=1.0, help="Blur HQ intensity for bevel")
    ap.add_argument("--grain-height-op", type=float, default=0.03, help="grain blend into height")
    ap.add_argument("--grain-height-blur", type=float, default=0.6, help="Blur HQ on grain feeding height (kills normal speckle)")
    ap.add_argument("--grain-angle-random", type=float, default=0.06)
    ap.add_argument("--grain-contrast-lo", type=float, default=0.35)
    ap.add_argument("--grain-contrast-hi", type=float, default=0.65)
    ap.add_argument("--rough-lo", type=float, default=0.66)
    ap.add_argument("--rough-hi", type=float, default=0.80)
    ap.add_argument("--rough-seam", type=float, default=0.86)
    ap.add_argument("--h2n-surface", type=float, default=100.0)
    ap.add_argument("--hbao-surface", type=float, default=256.0)
    args = ap.parse_args()

    tex = args.texture
    tex_root = REPO / "work" / "texture_workset" / tex
    up = tex_root / "upscaled_1024" / "block"
    sub = tex_root / "substance"
    res_dir = sub / f"{tex}.resources"
    sub.mkdir(parents=True, exist_ok=True)
    res_dir.mkdir(parents=True, exist_ok=True)

    # Copy upscaled base color + height into the package resources folder.
    shutil.copyfile(up / f"{tex}.png", res_dir / f"{tex}.png")
    shutil.copyfile(up / f"{tex}_height.png", res_dir / f"{tex}_height.png")

    uid = UID()

    # ---- graph output declarations ----
    out_uid = {o[0]: uid() for o in OUTPUTS}
    gout_xml = []
    for ident, label, usages, channels in OUTPUTS:
        us = "".join(
            f"<usage><components v=\"RGBA\"/><name v=\"{u[0]}\"/></usage>" for u in usages
        )
        ch = f"<channels v=\"{channels}\"/>" if channels else ""
        gout_xml.append(
            f"<graphoutput><identifier v=\"{ident}\"/><uid v=\"{out_uid[ident]}\"/>"
            f"<attributes><label v=\"{label}\"/></attributes><usages>{us}</usages>"
            f"{ch}<group v=\"Material\"/></graphoutput>"
        )

    nodes = []  # list of compNode xml strings
    gx = [0]

    def gpos():
        gx[0] += 160
        return f"{gx[0]} 0 0"

    def bitmap(resident, color):
        nu, ou = uid(), uid()
        cs = "" if color else "<parameter><name v=\"colorswitch\"/><relativeTo v=\"0\"/><paramValue><constantValueBool v=\"0\"/></paramValue></parameter>"
        nodes.append(
            f"<compNode><uid v=\"{nu}\"/><GUILayout><gpos v=\"{gpos()}\"/></GUILayout>"
            f"<compOutputs><compOutput><uid v=\"{ou}\"/><comptype v=\"{1 if color else 2}\"/></compOutput></compOutputs>"
            f"<compImplementation><compFilter><filter v=\"bitmap\"/><parameters>"
            f"<parameter><name v=\"bitmapresourcepath\"/><relativeTo v=\"0\"/><paramValue><constantValueString v=\"pkg:///Resources/{resident}?dependency={DEP_SELF}\"/></paramValue></parameter>"
            f"<parameter><name v=\"outputsize\"/><relativeTo v=\"0\"/><paramValue><constantValueInt2 v=\"10 10\"/></paramValue></parameter>"
            f"{cs}</parameters></compFilter></compImplementation></compNode>"
        )
        return nu, ou

    def uniform(value=None):
        nu, ou = uid(), uid()
        if value is None:
            params = "<parameter><name v=\"colorswitch\"/><relativeTo v=\"0\"/><paramValue><constantValueBool v=\"0\"/></paramValue></parameter>"
        else:
            params = (
                "<parameter><name v=\"colorswitch\"/><relativeTo v=\"0\"/><paramValue><constantValueBool v=\"0\"/></paramValue></parameter>"
                f"<parameter><name v=\"outputcolor\"/><relativeTo v=\"0\"/><paramValue><constantValueFloat4 v=\"{f4(value)}\"/></paramValue></parameter>"
            )
        nodes.append(
            f"<compNode><uid v=\"{nu}\"/><GUILayout><gpos v=\"{gpos()}\"/></GUILayout>"
            f"<compOutputs><compOutput><uid v=\"{ou}\"/><comptype v=\"2\"/></compOutput></compOutputs>"
            f"<compImplementation><compFilter><filter v=\"uniform\"/><parameters>{params}</parameters></compFilter></compImplementation></compNode>"
        )
        return nu, ou

    def levels(src, inlow=None, inhigh=None, outlow=None, outhigh=None):
        nu, ou = uid(), uid()
        p = []
        if inlow is not None:
            p.append(f"<parameter><name v=\"levelinlow\"/><relativeTo v=\"0\"/><paramValue><constantValueFloat4 v=\"{f4r(inlow)}\"/></paramValue></parameter>")
        if inhigh is not None:
            p.append(f"<parameter><name v=\"levelinhigh\"/><relativeTo v=\"0\"/><paramValue><constantValueFloat4 v=\"{inhigh} {inhigh} {inhigh} 1\"/></paramValue></parameter>")
        if outlow is not None:
            p.append(f"<parameter><name v=\"leveloutlow\"/><relativeTo v=\"0\"/><paramValue><constantValueFloat4 v=\"{f4r(outlow)}\"/></paramValue></parameter>")
        if outhigh is not None:
            p.append(f"<parameter><name v=\"levelouthigh\"/><relativeTo v=\"0\"/><paramValue><constantValueFloat4 v=\"{outhigh} {outhigh} {outhigh} 1\"/></paramValue></parameter>")
        nodes.append(
            f"<compNode><uid v=\"{nu}\"/><connections><connection><identifier v=\"input1\"/><connRef v=\"{src[0]}\"/><connRefOutput v=\"{src[1]}\"/></connection></connections>"
            f"<GUILayout><gpos v=\"{gpos()}\"/></GUILayout>"
            f"<compOutputs><compOutput><uid v=\"{ou}\"/><comptype v=\"2\"/></compOutput></compOutputs>"
            f"<compImplementation><compFilter><filter v=\"levels\"/><parameters>{''.join(p)}</parameters></compFilter></compImplementation></compNode>"
        )
        return nu, ou

    def blend(source, destination, opacity):
        nu, ou = uid(), uid()
        nodes.append(
            f"<compNode><uid v=\"{nu}\"/><connections>"
            f"<connection><identifier v=\"source\"/><connRef v=\"{source[0]}\"/><connRefOutput v=\"{source[1]}\"/></connection>"
            f"<connection><identifier v=\"destination\"/><connRef v=\"{destination[0]}\"/><connRefOutput v=\"{destination[1]}\"/></connection>"
            f"<connection><identifier v=\"opacity\"/><connRef v=\"{opacity[0]}\"/><connRefOutput v=\"{opacity[1]}\"/></connection>"
            f"</connections><GUILayout><gpos v=\"{gpos()}\"/></GUILayout>"
            f"<compOutputs><compOutput><uid v=\"{ou}\"/><comptype v=\"2\"/></compOutput></compOutputs>"
            f"<compImplementation><compFilter><filter v=\"blend\"/><parameters/></compFilter></compImplementation></compNode>"
        )
        return nu, ou

    def instance(path_ident, dep, params, out_ident, color_out):
        nu, ou = uid(), uid()
        return _instance(nu, ou, None, path_ident, dep, params, out_ident, color_out)

    def instance1(src_ident, src, path_ident, dep, params, out_ident, color_out):
        nu, ou = uid(), uid()
        conn = f"<connections><connection><identifier v=\"{src_ident}\"/><connRef v=\"{src[0]}\"/><connRefOutput v=\"{src[1]}\"/></connection></connections>"
        return _instance(nu, ou, conn, path_ident, dep, params, out_ident, color_out)

    def _instance(nu, ou, conn, path_ident, dep, params, out_ident, color_out):
        pxml = "".join(
            f"<parameter><name v=\"{n}\"/><relativeTo v=\"0\"/><paramValue><{t} v=\"{v}\"/></paramValue></parameter>"
            for (n, t, v) in params
        )
        nodes.append(
            f"<compNode><uid v=\"{nu}\"/>{conn or ''}<GUILayout><gpos v=\"{gpos()}\"/></GUILayout>"
            f"<compOutputs><compOutput><uid v=\"{ou}\"/><comptype v=\"{1 if color_out else 2}\"/></compOutput></compOutputs>"
            f"<compImplementation><compInstance><path v=\"pkg:///{path_ident}?dependency={dep}\"/>"
            f"<parameters>{pxml}</parameters>"
            f"<outputBridgings><outputBridging><uid v=\"{ou}\"/><identifier v=\"{out_ident}\"/></outputBridging></outputBridgings>"
            f"</compInstance></compImplementation></compNode>"
        )
        return nu, ou

    def output_bridge(src, out_ident):
        nu = uid()
        nodes.append(
            f"<compNode><uid v=\"{nu}\"/><connections><connection><identifier v=\"inputNodeOutput\"/>"
            f"<connRef v=\"{src[0]}\"/><connRefOutput v=\"{src[1]}\"/></connection></connections>"
            f"<GUILayout><gpos v=\"{gpos()}\"/></GUILayout>"
            f"<compImplementation><compOutputBridge><output v=\"{out_uid[out_ident]}\"/></compOutputBridge></compImplementation></compNode>"
        )

    # ===== build graph =====
    base = bitmap(tex, color=True)
    height = bitmap(f"{tex}_height", color=False)

    # seam mask: threshold the two source values (236=0.9255, 255=1.0); invert so seams=1
    seam_iso = levels(height, inlow=0.94, inhigh=0.98, outlow=1.0, outhigh=0.0)
    seam_blur = instance1("Source", seam_iso, "blur_hq_grayscale", DEP_BLUR,
                          [("Intensity", "constantValueFloat1", args.seam_blur)], "Blur_HQ", False)

    # directional grain
    grain = instance("directional_noise_1", DEP_DIRNOISE,
                     [("format", "constantValueInt32", 1),
                      ("angle_random", "constantValueFloat1", args.grain_angle_random),
                      ("disorder_speed", "constantValueFloat1", 0.5)], "output", False)
    grain_c = levels(grain, inlow=args.grain_contrast_lo, inhigh=args.grain_contrast_hi)

    # height
    plank_hi = uniform(args.plank_height)
    seam_lo = uniform(args.seam_height)
    h_groove = blend(source=seam_lo, destination=plank_hi, opacity=seam_blur)
    # grain for height is smoothed so it adds gentle fibre relief, not high-freq normal speckle
    grain_h = instance1("Source", grain_c, "blur_hq_grayscale", DEP_BLUR,
                        [("Intensity", "constantValueFloat1", args.grain_height_blur)], "Blur_HQ", False)
    op_grain = uniform(args.grain_height_op)
    h_final = blend(source=grain_h, destination=h_groove, opacity=op_grain)

    normal = instance1("input", h_final, "height_to_normal_world_units_2", DEP_H2N,
                       [("normal_format", "constantValueInt32", 0),
                        ("surface_size", "constantValueFloat1", args.h2n_surface)], "output", True)
    ao = instance1("input", h_final, "hbao", DEP_HBAO,
                   [("gpu_optim", "constantValueBool", 1),
                    ("use_world_units", "constantValueBool", 1),
                    ("surface_size", "constantValueFloat1", args.hbao_surface)], "output", False)

    # roughness
    r_grain = levels(grain_c, outlow=args.rough_lo, outhigh=args.rough_hi)
    r_seam = uniform(args.rough_seam)
    r_final = blend(source=r_seam, destination=r_grain, opacity=seam_blur)

    metal = uniform()  # 0

    output_bridge(base, "base_color")
    output_bridge(metal, "base_metalness")
    output_bridge(r_final, "specular_roughness")
    output_bridge(h_final, "height")
    output_bridge(normal, "normal")
    output_bridge(ao, "ambient_occlusion")

    # ===== assemble package =====
    deps_xml = "".join(
        f"<dependency><filename v=\"{fn}\"/><uid v=\"{u}\"/><type v=\"package\"/><fileUID v=\"0\"/><versionUID v=\"0\"/></dependency>"
        for fn, u in DEPS
    )
    roots_xml = "".join(
        f"<rootOutput><output v=\"{out_uid[o[0]]}\"/><format v=\"0\"/><usertag v=\"\"/></rootOutput>"
        for o in OUTPUTS
    )

    def resource(ident):
        ru = uid()
        rel = f"{tex}.resources/{ident}.png"
        return (
            f"<resource><identifier v=\"{ident}\"/><uid v=\"{ru}\"/><type v=\"bitmap\"/>"
            f"<colorSpace v=\"[use_embedded_profile]\"/><format v=\"png\"/>"
            f"<filepath v=\"{rel}\"/><source><externalcopy><filename v=\"{rel}\"/></externalcopy></source></resource>"
        )

    res_xml = resource(tex) + resource(f"{tex}_height")

    pkg = (
        "<?xml version=\"1.0\" encoding=\"UTF-8\"?>"
        "<package><identifier v=\"" + tex + "\"/>"
        "<formatVersion v=\"1.1.0.202502\"/><updaterVersion v=\"1.1.0.202502\"/>"
        "<fileUID v=\"{a1b2c3d4-0000-4000-8000-" + f"{uid():012d}" + "}\"/><versionUID v=\"0\"/>"
        "<dependencies>" + deps_xml + "</dependencies>"
        "<content><graph><identifier v=\"" + tex + "\"/><uid v=\"" + str(uid()) + "\"/>"
        "<graphtype v=\"material\"/><attributes><materialModel v=\"openpbr_v1_1\"/></attributes>"
        "<graphOutputs>" + "".join(gout_xml) + "</graphOutputs>"
        "<compNodes>" + "".join(nodes) + "</compNodes>"
        "<baseParameters>"
        "<parameter><name v=\"outputsize\"/><relativeTo v=\"0\"/><paramValue><constantValueInt2 v=\"10 10\"/></paramValue></parameter>"
        "</baseParameters>"
        "<options><option><name v=\"defaultParentSize\"/><value v=\"10x10\"/></option></options>"
        "<root><rootOutputs>" + roots_xml + "</rootOutputs></root></graph>"
        "<group><uid v=\"" + str(uid()) + "\"/><identifier v=\"Resources\"/><content>"
        + res_xml +
        "</content></group></content></package>"
    )

    out_path = sub / f"{tex}.sbs"
    out_path.write_text(pkg, encoding="utf-8")
    print(f"Wrote {out_path}  ({len(nodes)} comp nodes)")


if __name__ == "__main__":
    main()
