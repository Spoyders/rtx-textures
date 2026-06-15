#!/usr/bin/env python3
"""
build_ice_sbs.py - Parametric Substance .sbs generator for the ICE category.

CLI-only workflow (no pysbs/SAT). Writes a Substance Designer .sbs XML file
directly, using the same proven node grammar as tools/build_plank_sbs.py
(dependency blocks by uid; compFilter built-ins uniform/levels/blend/bitmap;
compInstance for library nodes; compOutputBridge to graph outputs; Resources
group for bitmaps).

Ice is NOT planks. Two structural differences drove this graph:

1. The source LabPBR `_n` alpha (our usual `_height.png` guide) is FLAT 255 for
   ice / packed_ice / blue_ice -- it encodes no relief at all. So height is built
   ENTIRELY procedurally here; there is no source height to threshold.
2. The vanilla read is a noise-like blue mottle (R/G vary, B ~constant), not the
   banded seam/plank layout. Identity = that mottle + a faint diagonal clear vein.
   We preserve it by passing the vanilla bitmap straight to base_color and by
   deriving a luminance mask from the same bitmap so procedural detail clings to
   the original pixels.

Ice also needs DEPTH/translucency, not just surface relief. That lives in:
  - a low-frequency "cloudy depth" field (clouds_2) -> gentle height swell, AO,
    roughness contrast, and a `subsurface` output for LabPBR _s blue,
  - base-color alpha (regular ice) / subsurface scattering (packed+blue ice),
    handled at pack time (see tools/pack_labpbr_export.py --base-alpha/--sss-mode).

Graph shape (shared; variants differ only by parameters):

  Input Reference
    base    = bitmap  upscaled_1024/<tex>.png  (color)          -> base_color
    base_l  = bitmap  upscaled_1024/<tex>.png  (grayscale lum)  (identity mask)
  Internal Depth
    cloud   = clouds_2 -> Levels(contrast)                       cloudy field
  Surface Detail
    crack   = directional_noise_1 -> Levels(thin dark veins)     diagonal cracks
    bubble  = bnw_spots_1 -> Levels(sparse small dots)           trapped bubbles
    frost   = fractal_sum_2 -> Blur HQ                           fine frost grain
  Height / Normal / AO  (low amplitude -- ice is nearly flat)
    h0      = Uniform(0.5)
    h_cloud = Blend(cloud over h0,    op=cloud_h_op)             broad swell
    h_crk   = Blend(Uniform(crack_lo) over h_cloud, mask=crack)  incised grooves
    h_bub   = Blend(Uniform(bub_lo)   over h_crk,   mask=bubble) bubble dimples
    h_final = Blend(frost over h_bub, op=frost_h_op)             micro frost
    normal  = Height To Normal World Units (normal_format=0, DirectX/Y-)
    ao      = HBAO(h_final)
  Roughness  (clear = glossy, cloudy/frosted = rougher)
    r_cloud = Levels(cloud -> [rough_clear, rough_cloudy])
    r_frost = Blend(Uniform(rough_frost) over r_cloud, mask=frost_mask) (subtle)
    r_final = Blend(Uniform(rough_crack) over r_frost, mask=crack)      (subtle)
  Subsurface (for _s blue on opaque variants)
    sss     = Levels(cloud) -> grayscale cloudiness                 -> subsurface
  Metalness = Uniform(0)

Every Blend uses an opacity input (a real mask, or a Uniform constant used as a
flat mask) -- the only Blend grammar proven to cook.

GOTCHA (same as planks): the graph base parameter `outputsize` MUST be "10 10"
or the procedural generators cook at 256 instead of 1024.
"""

import argparse
import shutil
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

# Library dependencies. The 4 proven ones reuse the plank uids; 3 new generators
# get fresh uids. Filenames are the installed library packages; paths in nodes
# use the GRAPH identifier inside each package (verified present).
DEP_HBAO = 1297162667
DEP_H2N = 1573560753
DEP_SELF = 1573557647
DEP_DIRNOISE = 1573565996
DEP_BLUR = 1573568250
DEP_CLOUDS = 1600000001
DEP_FRACTAL = 1600000002
DEP_SPOTS = 1600000003

DEPS = [
    ("sbs://hbao_2.sbs", DEP_HBAO),
    ("sbs://height_to_normal_world_units.sbs", DEP_H2N),
    ("?himself", DEP_SELF),
    ("sbs://noise_directional_noise_1_v2.sbs", DEP_DIRNOISE),
    ("sbs://blur_hq.sbs", DEP_BLUR),
    ("sbs://clouds_2.sbs", DEP_CLOUDS),
    ("sbs://fractal_sum_2.sbs", DEP_FRACTAL),
    ("sbs://noise_bnw_spots_1.sbs", DEP_SPOTS),
]

# Graph outputs: (identifier, label, [usages], channels_attr_or_None)
OUTPUTS = [
    ("base_color", "Base color", [("baseColor",)], None),
    ("base_metalness", "Metalness", [("metalness",), ("metallic",)], "2"),
    ("specular_roughness", "Specular roughness", [("specularRoughness",), ("roughness",)], "2"),
    ("height", "Height", [("height",)], "2"),
    ("normal", "Normal", [("normal",)], None),
    ("ambient_occlusion", "Ambient occlusion", [("ambientOcclusion",)], "2"),
    ("subsurface", "Subsurface", [("scattering",)], "2"),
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
    # --- internal cloudy depth ---
    ap.add_argument("--cloud-lo", type=float, default=0.30, help="Levels in-low on clouds (contrast)")
    ap.add_argument("--cloud-hi", type=float, default=0.85, help="Levels in-high on clouds (contrast)")
    ap.add_argument("--cloud-h-op", type=float, default=0.05, help="cloud swell into height")
    ap.add_argument("--sss-lo", type=float, default=0.45, help="subsurface out-low (cloudiness floor)")
    ap.add_argument("--sss-hi", type=float, default=1.0, help="subsurface out-high")
    # --- cracks (directional veins) ---
    ap.add_argument("--crack-scale", type=int, default=3, help="lower=longer/larger veins")
    ap.add_argument("--crack-angle", type=float, default=45.0)
    ap.add_argument("--crack-wander", type=float, default=0.25, help="angle_random")
    ap.add_argument("--crack-iso-lo", type=float, default=0.70, help="Levels in-low isolating veins (higher=fewer)")
    ap.add_argument("--crack-iso-hi", type=float, default=0.82, help="Levels in-high isolating veins")
    ap.add_argument("--crack-blur", type=float, default=0.4, help="Blur HQ on crack mask -> rounded grooves")
    ap.add_argument("--crack-depth", type=float, default=0.38, help="groove floor height (lower=deeper)")
    ap.add_argument("--crack-rough", type=float, default=0.30, help="roughness inside cracks")
    # --- bubbles ---
    ap.add_argument("--bubble-scale", type=int, default=10)
    ap.add_argument("--bubble-iso-lo", type=float, default=0.74, help="Levels in-low (sparser=higher)")
    ap.add_argument("--bubble-iso-hi", type=float, default=0.86)
    ap.add_argument("--bubble-h", type=float, default=0.60, help="bubble height (>0.5 raised lens)")
    # --- frost ---
    ap.add_argument("--frost-blur", type=float, default=0.5)
    ap.add_argument("--frost-h-op", type=float, default=0.02, help="frost micro relief into height")
    ap.add_argument("--frost-iso-lo", type=float, default=0.55, help="Levels isolating frost for roughness")
    ap.add_argument("--frost-iso-hi", type=float, default=0.95)
    ap.add_argument("--frost-rough", type=float, default=0.40, help="roughness on frosted speckle")
    # --- roughness band (clear..cloudy) ---
    ap.add_argument("--rough-clear", type=float, default=0.10, help="glossy clear ice")
    ap.add_argument("--rough-cloudy", type=float, default=0.32, help="rougher cloudy regions")
    # --- normal / AO ---
    ap.add_argument("--h2n-surface", type=float, default=350.0, help="larger=flatter normal (ice is near-flat)")
    ap.add_argument("--hbao-surface", type=float, default=300.0)
    args = ap.parse_args()

    tex = args.texture
    tex_root = REPO / "work" / "texture_workset" / tex
    up = tex_root / "upscaled_1024" / "block"
    sub = tex_root / "substance"
    res_dir = sub / f"{tex}.resources"
    sub.mkdir(parents=True, exist_ok=True)
    res_dir.mkdir(parents=True, exist_ok=True)

    # Only the base color is needed as a resource (height is fully procedural).
    shutil.copyfile(up / f"{tex}.png", res_dir / f"{tex}.png")

    uid = UID()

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

    nodes = []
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
    # (luminance bitmap kept available as an identity-aligned mask source if needed)
    _base_l = bitmap(tex, color=False)

    # --- internal cloudy depth ---
    cloud = instance("clouds_2", DEP_CLOUDS, [], "Clouds_2", False)
    cloud_c = levels(cloud, inlow=args.cloud_lo, inhigh=args.cloud_hi)

    # --- cracks: directional veins, isolated to thin lines (white lines on black) ---
    crack = instance("directional_noise_1", DEP_DIRNOISE,
                     [("format", "constantValueInt32", 1),
                      ("scale", "constantValueInt32", args.crack_scale),
                      ("angle", "constantValueFloat1", args.crack_angle),
                      ("angle_random", "constantValueFloat1", args.crack_wander),
                      ("disorder_speed", "constantValueFloat1", 0.6)], "output", False)
    crack_iso = levels(crack, inlow=args.crack_iso_lo, inhigh=args.crack_iso_hi,
                       outlow=0.0, outhigh=1.0)
    # round the hard 1px vein edges so grooves read as smooth incisions, not pixel speckle
    crack_m = instance1("Source", crack_iso, "blur_hq_grayscale", DEP_BLUR,
                        [("Intensity", "constantValueFloat1", args.crack_blur)], "Blur_HQ", False)

    # --- bubbles: sparse small dots (white dots on black) ---
    bubble = instance("bnw_spots_1", DEP_SPOTS,
                      [("scale", "constantValueInt32", args.bubble_scale),
                       ("disorder", "constantValueFloat1", 1.0)], "output", False)
    bubble_iso = levels(bubble, inlow=args.bubble_iso_lo, inhigh=args.bubble_iso_hi,
                        outlow=0.0, outhigh=1.0)

    # --- frost: fine fractal grain, slightly blurred ---
    frost = instance("fractal_sum_2", DEP_FRACTAL, [], "Fractal_Sum_2", False)
    frost_b = instance1("Source", frost, "blur_hq_grayscale", DEP_BLUR,
                        [("Intensity", "constantValueFloat1", args.frost_blur)], "Blur_HQ", False)
    frost_iso = levels(frost_b, inlow=args.frost_iso_lo, inhigh=args.frost_iso_hi,
                       outlow=0.0, outhigh=1.0)

    # --- height (low amplitude) ---
    h0 = uniform(0.5)
    op_cloud = uniform(args.cloud_h_op)
    h_cloud = blend(source=cloud_c, destination=h0, opacity=op_cloud)
    crack_lo = uniform(args.crack_depth)
    h_crk = blend(source=crack_lo, destination=h_cloud, opacity=crack_m)
    bub_hi = uniform(args.bubble_h)
    h_bub = blend(source=bub_hi, destination=h_crk, opacity=bubble_iso)
    op_frost = uniform(args.frost_h_op)
    h_final = blend(source=frost_b, destination=h_bub, opacity=op_frost)

    normal = instance1("input", h_final, "height_to_normal_world_units_2", DEP_H2N,
                       [("normal_format", "constantValueInt32", 0),
                        ("surface_size", "constantValueFloat1", args.h2n_surface)], "output", True)
    ao = instance1("input", h_final, "hbao", DEP_HBAO,
                   [("gpu_optim", "constantValueBool", 1),
                    ("use_world_units", "constantValueBool", 1),
                    ("surface_size", "constantValueFloat1", args.hbao_surface)], "output", False)

    # --- roughness: clear..cloudy band, plus frost + crack accents ---
    r_cloud = levels(cloud_c, outlow=args.rough_clear, outhigh=args.rough_cloudy)
    r_frost_u = uniform(args.frost_rough)
    r_frost = blend(source=r_frost_u, destination=r_cloud, opacity=frost_iso)
    r_crack_u = uniform(args.crack_rough)
    r_final = blend(source=r_crack_u, destination=r_frost, opacity=crack_m)

    # --- subsurface (cloudiness remap) for _s blue packing on opaque variants ---
    sss = levels(cloud_c, outlow=args.sss_lo, outhigh=args.sss_hi)

    metal = uniform()  # 0

    output_bridge(base, "base_color")
    output_bridge(metal, "base_metalness")
    output_bridge(r_final, "specular_roughness")
    output_bridge(h_final, "height")
    output_bridge(normal, "normal")
    output_bridge(ao, "ambient_occlusion")
    output_bridge(sss, "subsurface")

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

    res_xml = resource(tex)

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
