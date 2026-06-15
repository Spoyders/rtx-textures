#!/usr/bin/env python3
"""Nearest-neighbor upscale extracted texture work folders for Substance Designer."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from PIL import Image


def upscale_png(src: Path, dst: Path, target_size: int) -> tuple[int, int]:
    with Image.open(src) as image:
        width, height = image.size
        if width <= 0:
            raise ValueError(f"Invalid image width for {src}")
        scale = target_size / width
        out_size = (target_size, max(1, round(height * scale)))
        resampling = getattr(Image.Resampling, "NEAREST", Image.NEAREST)
        out = image.resize(out_size, resampling)
        dst.parent.mkdir(parents=True, exist_ok=True)
        out.save(dst)
        return out_size


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workset-root", type=Path, default=Path("work/texture_workset"))
    parser.add_argument("--target-size", type=int, default=1024)
    parser.add_argument("--output-name", default=None)
    args = parser.parse_args()

    output_name = args.output_name or f"upscaled_{args.target_size}"
    rows: list[dict[str, str]] = []

    for texture_folder in sorted(p for p in args.workset_root.iterdir() if p.is_dir() and not p.name.startswith("_")):
        source = texture_folder / "source_16"
        if not source.exists():
            continue
        for png in sorted(source.rglob("*.png")):
            rel = png.relative_to(source)
            dst = texture_folder / output_name / rel
            out_width, out_height = upscale_png(png, dst, args.target_size)
            rows.append({
                "texture": texture_folder.name,
                "source": str(png),
                "output": str(dst),
                "output_size": f"{out_width}x{out_height}",
            })

    report = args.workset_root / f"_upscale_{args.target_size}.csv"
    with report.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["texture", "source", "output", "output_size"])
        writer.writeheader()
        writer.writerows(rows)

    print(f"upscaled_files={len(rows)}")
    print(f"target_size={args.target_size}")
    print(f"report={report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
