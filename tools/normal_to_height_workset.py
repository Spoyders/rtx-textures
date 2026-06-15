#!/usr/bin/env python3
"""Extract Minecraft Java PBR height maps from workset normal maps."""

from __future__ import annotations

import argparse
import csv
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import numpy as np
from PIL import Image

try:
    import scipy.sparse as sp
    import scipy.sparse.linalg as spla
except Exception:  # pragma: no cover - exercised when scipy is not installed
    sp = None
    spla = None


FIELDNAMES = [
    "status",
    "texture",
    "source",
    "dimensions",
    "format",
    "green_invert",
    "height_source",
    "output_source",
    "output_upscaled",
    "height_range",
    "alpha_range",
    "alpha_corr",
    "warnings",
]


@dataclass
class ConversionResult:
    height_u8: np.ndarray
    height_range: float
    alpha_range: int | None
    alpha_corr: float | None
    warnings: list[str]


def find_labpbr_declaration(workspace: Path) -> bool:
    for rel in (
        Path("source_packs/vanilla_mashup_pbr_16x/assets/minecraft/optifine/texture.properties"),
        Path("exports/resource_pack/assets/minecraft/optifine/texture.properties"),
    ):
        path = workspace / rel
        if path.exists():
            text = path.read_text(encoding="utf-8", errors="ignore").lower()
            if "format=lab-pbr" in text:
                return True
    return False


def resolve_format(requested: str, workspace: Path) -> tuple[str, str | None]:
    if requested != "auto":
        return requested, None
    if find_labpbr_declaration(workspace):
        return "labpbr", "format_auto_labpbr_from_texture_properties"
    return "labpbr", "format_auto_default_labpbr"


def decode_green_invert(requested: str, material_format: str) -> tuple[bool, str | None]:
    if requested == "true":
        return True, None
    if requested == "false":
        return False, None
    if material_format == "labpbr":
        return False, "green_auto_false_labpbr_directx_y_minus"
    return False, "green_auto_false_default"


def decode_normal_slopes(arr_u8: np.ndarray, material_format: str, green_invert: bool) -> tuple[np.ndarray, np.ndarray, list[str]]:
    warnings: list[str] = []
    rgb = arr_u8[..., :3].astype(np.float64) / 255.0
    nx = rgb[..., 0] * 2.0 - 1.0
    ny = rgb[..., 1] * 2.0 - 1.0
    if green_invert:
        ny = -ny

    if material_format == "oldpbr":
        nz = rgb[..., 2] * 2.0 - 1.0
        warnings.append("oldpbr_rgb_z_used")
    else:
        xy_len2 = nx * nx + ny * ny
        if float(np.max(xy_len2)) > 1.0:
            warnings.append("xy_length_exceeds_unit_clamped")
        nz = np.sqrt(np.maximum(1.0 - xy_len2, 1.0e-6))
        warnings.append("labpbr_blue_treated_as_ao_not_z")

    if float(np.min(nz)) < 0.05:
        warnings.append("very_low_reconstructed_z_large_slopes")

    # For a height field h(x,y), tangent-space normal is approximately
    # normalize((-dh/dx, -dh/dy, 1)). Image y is treated as down-positive,
    # matching LabPBR's DirectX Y- convention after the optional green flip.
    p = -nx / np.maximum(nz, 1.0e-6)
    q = -ny / np.maximum(nz, 1.0e-6)
    return p, q, warnings


def integrate_gradients(p: np.ndarray, q: np.ndarray) -> np.ndarray:
    height, width = p.shape
    if height <= 0 or width <= 0:
        raise ValueError("Cannot integrate an empty gradient field")
    if height == 1 and width == 1:
        return np.zeros((1, 1), dtype=np.float64)

    return integrate_sparse(p, q) if sp is not None and spla is not None else integrate_dense(p, q)


def gradient_equations(p: np.ndarray, q: np.ndarray) -> Iterable[tuple[int, int, float]]:
    height, width = p.shape
    for y in range(height):
        for x in range(width - 1):
            left = y * width + x
            right = left + 1
            yield left, right, 0.5 * float(p[y, x] + p[y, x + 1])
    for y in range(height - 1):
        for x in range(width):
            top = y * width + x
            bottom = top + width
            yield top, bottom, 0.5 * float(q[y, x] + q[y + 1, x])


def integrate_dense(p: np.ndarray, q: np.ndarray) -> np.ndarray:
    height, width = p.shape
    n = height * width
    eqs = list(gradient_equations(p, q))
    a = np.zeros((len(eqs) + 1, n), dtype=np.float64)
    b = np.zeros(len(eqs) + 1, dtype=np.float64)
    for row, (left, right, delta) in enumerate(eqs):
        a[row, left] = -1.0
        a[row, right] = 1.0
        b[row] = delta
    a[-1, :] = 1.0 / n
    solution, *_ = np.linalg.lstsq(a, b, rcond=None)
    return solution.reshape((height, width))


def integrate_sparse(p: np.ndarray, q: np.ndarray) -> np.ndarray:
    height, width = p.shape
    n = height * width
    eqs = list(gradient_equations(p, q))
    rows: list[int] = []
    cols: list[int] = []
    data: list[float] = []
    b = np.zeros(len(eqs) + 1, dtype=np.float64)
    for row, (left, right, delta) in enumerate(eqs):
        rows.extend([row, row])
        cols.extend([left, right])
        data.extend([-1.0, 1.0])
        b[row] = delta
    mean_row = len(eqs)
    for col in range(n):
        rows.append(mean_row)
        cols.append(col)
        data.append(1.0 / n)
    a = sp.csr_matrix((data, (rows, cols)), shape=(len(eqs) + 1, n))
    solution = spla.lsqr(a, b, atol=1.0e-10, btol=1.0e-10)[0]
    return solution.reshape((height, width))


def alpha_as_height(arr_u8: np.ndarray) -> np.ndarray | None:
    if arr_u8.shape[-1] < 4:
        return None
    alpha = arr_u8[..., 3].astype(np.float64)
    if int(alpha.max()) == int(alpha.min()):
        return None
    return alpha


def pearson(a: np.ndarray, b: np.ndarray) -> float | None:
    av = a.astype(np.float64).ravel()
    bv = b.astype(np.float64).ravel()
    av -= float(av.mean())
    bv -= float(bv.mean())
    denom = math.sqrt(float(np.dot(av, av) * np.dot(bv, bv)))
    if denom <= 1.0e-12:
        return None
    return float(np.dot(av, bv) / denom)


def normalize_height(height: np.ndarray, alpha_hint: np.ndarray | None) -> tuple[np.ndarray, float, float | None]:
    corr: float | None = None
    if alpha_hint is not None:
        corr = pearson(height, alpha_hint)
        if corr is not None and corr < 0:
            height = -height
            corr = -corr

    min_value = float(np.min(height))
    max_value = float(np.max(height))
    height_range = max_value - min_value
    if height_range <= 1.0e-9:
        return np.full(height.shape, 128, dtype=np.uint8), height_range, corr

    normalized = (height - min_value) / height_range
    return np.rint(np.clip(normalized, 0.0, 1.0) * 255.0).astype(np.uint8), height_range, corr


def convert_normal(path: Path, material_format: str, green_invert: bool) -> ConversionResult:
    with Image.open(path) as image:
        rgba = image.convert("RGBA")
        arr = np.array(rgba)

    p, q, warnings = decode_normal_slopes(arr, material_format, green_invert)
    integrated = integrate_gradients(p, q)
    alpha = alpha_as_height(arr)
    alpha_range = None if alpha is None else int(alpha.max() - alpha.min())
    if alpha_range:
        warnings.append("alpha_height_present_not_used_as_source")
    else:
        warnings.append("alpha_height_missing_or_constant")
    height_u8, height_range, alpha_corr = normalize_height(integrated, alpha)
    return ConversionResult(height_u8, height_range, alpha_range, alpha_corr, warnings)


def extract_minecraft_height(path: Path) -> ConversionResult:
    with Image.open(path) as image:
        rgba = image.convert("RGBA")
        arr = np.array(rgba)

    alpha = arr[..., 3]
    alpha_range = int(alpha.max() - alpha.min())
    warnings: list[str] = ["minecraft_height_from_normal_alpha"]
    if alpha_range == 0:
        warnings.append("alpha_height_constant")
    return ConversionResult(alpha.copy(), float(alpha_range), alpha_range, 1.0 if alpha_range else None, warnings)


def output_name_for(normal_path: Path) -> str:
    stem = normal_path.stem
    if stem.endswith("_n"):
        stem = stem[:-2]
    return f"{stem}_height.png"


def write_height_outputs(
    source: Path,
    source_root: Path,
    texture_folder: Path,
    height_u8: np.ndarray,
    target_size: int,
    overwrite: bool,
    dry_run: bool,
) -> tuple[str, str, str | None]:
    rel = source.relative_to(source_root)
    out_name = output_name_for(source)
    output_source = source.parent / out_name
    output_upscaled = texture_folder / f"upscaled_{target_size}" / rel.parent / out_name

    existing = [str(p) for p in (output_source, output_upscaled) if p.exists()]
    if existing and not overwrite:
        return str(output_source), str(output_upscaled), "outputs_exist_use_overwrite"

    if not dry_run:
        output_source.parent.mkdir(parents=True, exist_ok=True)
        output_upscaled.parent.mkdir(parents=True, exist_ok=True)
        image_source = Image.fromarray(height_u8)
        image_source.save(output_source)
        resampling = getattr(Image.Resampling, "NEAREST", Image.NEAREST)
        width, height = image_source.size
        scale = target_size / width
        out_size = (target_size, max(1, round(height * scale)))
        image_upscaled = image_source.resize(out_size, resampling)
        image_upscaled.save(output_upscaled)

    return str(output_source), str(output_upscaled), None


def iter_texture_folders(workset_root: Path) -> Iterable[Path]:
    for path in sorted(workset_root.iterdir()):
        if path.is_dir() and not path.name.startswith("_"):
            yield path


def should_include(texture_folder: Path, limit: str | None) -> bool:
    if not limit:
        return True
    return texture_folder.name.lower() == limit.lower()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workset-root", type=Path, default=Path("work/texture_workset"))
    parser.add_argument("--source", default="source_16")
    parser.add_argument("--target-size", type=int, default=1024)
    parser.add_argument("--green-invert", choices=["auto", "true", "false"], default="auto")
    parser.add_argument("--format", choices=["auto", "labpbr", "oldpbr"], default="auto")
    parser.add_argument(
        "--height-source",
        choices=["minecraft", "integrated-normal"],
        default="minecraft",
        help="minecraft extracts the exact PBR height channel from _n alpha; integrated-normal reconstructs an approximate height from normal XY.",
    )
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--limit", default=None, help="Only process this exact texture folder name.")
    parser.add_argument("--report", type=Path, default=None)
    args = parser.parse_args()

    workspace = Path.cwd()
    material_format, format_warning = resolve_format(args.format, workspace)
    green_invert, green_warning = decode_green_invert(args.green_invert, material_format)
    report = args.report or args.workset_root / f"_normal_to_height_{args.target_size}.csv"
    rows: list[dict[str, str]] = []

    for texture_folder in iter_texture_folders(args.workset_root):
        if not should_include(texture_folder, args.limit):
            continue
        source_root = texture_folder / args.source
        if not source_root.exists():
            rows.append({
                "status": "skipped",
                "texture": texture_folder.name,
                "source": str(source_root),
                "dimensions": "",
                "format": material_format,
                "green_invert": str(green_invert).lower(),
                "height_source": args.height_source,
                "output_source": "",
                "output_upscaled": "",
                "height_range": "",
                "alpha_range": "",
                "alpha_corr": "",
                "warnings": "source_folder_missing",
            })
            continue

        normals = sorted(source_root.rglob("*_n.png"))
        if not normals:
            rows.append({
                "status": "skipped",
                "texture": texture_folder.name,
                "source": str(source_root),
                "dimensions": "",
                "format": material_format,
                "green_invert": str(green_invert).lower(),
                "height_source": args.height_source,
                "output_source": "",
                "output_upscaled": "",
                "height_range": "",
                "alpha_range": "",
                "alpha_corr": "",
                "warnings": "no_normal_maps",
            })
            continue

        for normal in normals:
            warnings = [w for w in (format_warning, green_warning) if w]
            output_source = ""
            output_upscaled = ""
            try:
                with Image.open(normal) as image:
                    dimensions = image.size

                result = (
                    extract_minecraft_height(normal)
                    if args.height_source == "minecraft"
                    else convert_normal(normal, material_format, green_invert)
                )
                output_source, output_upscaled, write_warning = write_height_outputs(
                    normal,
                    source_root,
                    texture_folder,
                    result.height_u8,
                    args.target_size,
                    args.overwrite,
                    args.dry_run,
                )
                all_warnings = warnings + result.warnings
                status = "dry_run" if args.dry_run else "processed"
                if write_warning:
                    all_warnings.append(write_warning)
                    status = "skipped"

                rows.append({
                    "status": status,
                    "texture": texture_folder.name,
                    "source": str(normal),
                    "dimensions": f"{dimensions[0]}x{dimensions[1]}",
                    "format": material_format,
                    "green_invert": str(green_invert).lower(),
                    "height_source": args.height_source,
                    "output_source": output_source,
                    "output_upscaled": output_upscaled,
                    "height_range": f"{result.height_range:.6g}",
                    "alpha_range": "" if result.alpha_range is None else str(result.alpha_range),
                    "alpha_corr": "" if result.alpha_corr is None else f"{result.alpha_corr:.6f}",
                    "warnings": ";".join(dict.fromkeys(all_warnings)),
                })
            except Exception as exc:
                rows.append({
                    "status": "error",
                    "texture": texture_folder.name,
                    "source": str(normal),
                    "dimensions": "",
                    "format": material_format,
                    "green_invert": str(green_invert).lower(),
                    "height_source": args.height_source,
                    "output_source": output_source,
                    "output_upscaled": output_upscaled,
                    "height_range": "",
                    "alpha_range": "",
                    "alpha_corr": "",
                    "warnings": ";".join(warnings + [f"{type(exc).__name__}: {exc}"]),
                })

    if not args.dry_run:
        report.parent.mkdir(parents=True, exist_ok=True)
    with report.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)

    processed = sum(1 for row in rows if row["status"] == "processed")
    skipped = sum(1 for row in rows if row["status"] == "skipped")
    errors = sum(1 for row in rows if row["status"] == "error")
    dry_run = sum(1 for row in rows if row["status"] == "dry_run")
    print(f"processed={processed}")
    print(f"dry_run={dry_run}")
    print(f"skipped={skipped}")
    print(f"errors={errors}")
    print(f"format={material_format}")
    print(f"green_invert={str(green_invert).lower()}")
    print(f"report={report}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
