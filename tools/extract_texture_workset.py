#!/usr/bin/env python3
"""Extract spreadsheet-listed texture groups from the 16x PBR source pack."""

from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
import xml.etree.ElementTree as ET


AREA_HEADERS = {
    "Cherry Grove/Treehouse",
    "Beach & Cave",
    "Ice Floes",
    "Shipwreck",
    "Ruins",
    "Enchanted Glade",
    "Lighthouse",
    "Landscape",
    "Mob Arena",
}

ALIASES = {
    "azalea": ["azalea_plant", "azalea_top", "azalea_side"],
    "birch_eaves": ["birch_trapdoor", "birch_planks"],
    "birch_wood": ["birch_log", "birch_log_top"],
    "block_of_coal": ["coal_block"],
    "block_of_raw_gold": ["raw_gold_block"],
    "bone_block": ["bone_block_side", "bone_block_top"],
    "brewing_stand": ["brewing_stand", "brewing_stand_base"],
    "candle": ["candle", "candle_lit"],
    "cauldron": ["cauldron_inner", "cauldron_side", "cauldron_top", "cauldron_bottom"],
    "cherry_wood": ["cherry_log", "cherry_log_top"],
    "chest": ["chest", "normal", "normal_left", "normal_right"],
    "dark_oak_wood": ["dark_oak_log", "dark_oak_log_top"],
    "decorative_pot": ["decorated_pot_base", "decorated_pot_side"],
    "double_chest": ["normal_double", "normal_left", "normal_right"],
    "dripstone": ["dripstone_block", "pointed_dripstone"],
    "flower_pot": ["flower_pot", "potted"],
    "grass": ["grass_block_top", "grass_block_side", "grass_block_snow", "short_grass"],
    "hay_bale": ["hay_block_side", "hay_block_top"],
    "heavy_weighted_pressure_plate": ["heavy_weighted_pressure_plate", "iron_block"],
    "iron_block": ["iron_block"],
    "iron_blocks": ["iron_block"],
    "light_weighted_pressure_plate": ["light_weighted_pressure_plate", "gold_block"],
    "lilypad": ["lily_pad"],
    "magma_block": ["magma"],
    "mangrove_wood": ["mangrove_log", "mangrove_log_top"],
    "noteblock": ["note_block"],
    "oak_wood": ["oak_log", "oak_log_top"],
    "oxidised_copper": ["oxidized_copper"],
    "pale_moss_block": ["pale_moss"],
    "pale_oak_wood": ["pale_oak_log", "pale_oak_log_top"],
    "pink_petals_1": ["pink_petals"],
    "pink_petals_2": ["pink_petals"],
    "pink_petals_3": ["pink_petals"],
    "pink_petals_4": ["pink_petals"],
    "redstone": ["redstone_dust_dot", "redstone_dust_line", "redstone_block"],
    "skeleton_skull": ["skeleton"],
    "smooth_quartz_block": ["quartz_block_side", "quartz_block_top", "quartz_block_bottom"],
    "smooth_stone_slab": ["smooth_stone_slab_side", "smooth_stone"],
    "snow_block": ["snow"],
    "spruce_wood": ["spruce_log", "spruce_log_top"],
    "sticky_piston": ["piston_top_sticky", "piston_side", "piston_bottom"],
    "stone_brick": ["stone_bricks"],
    "stripped_birch_wood": ["stripped_birch_log", "stripped_birch_log_top"],
    "stripped_dark_oak_wood": ["stripped_dark_oak_log", "stripped_dark_oak_log_top"],
    "stripped_oak_wood": ["stripped_oak_log", "stripped_oak_log_top"],
    "stripped_pale_oak_wood": ["stripped_pale_oak_log", "stripped_pale_oak_log_top"],
    "stripped_spruce_wood": ["stripped_spruce_log", "stripped_spruce_log_top"],
    "stripped_warped_hyphae": ["stripped_warped_stem", "stripped_warped_stem_top"],
    "torch": ["torch", "wall_torch"],
    "vines": ["vine"],
    "warped_slab": ["warped_planks"],
    "water": ["water_still", "water_flow", "water_overlay"],
    "waxed_block_of_copper": ["copper_block"],
    "waxed_exposed_copper_grate": ["exposed_copper_grate"],
    "waxed_exposed_copper_trapdoor": ["exposed_copper_trapdoor"],
    "white_bed": ["white"],
    "wither_skeleton_skull": ["wither_skeleton"],
    "yellow_terrracotta": ["yellow_terracotta"],
}


def cell_text(cell: ET.Element, shared: list[str], ns: dict[str, str]) -> str:
    value = cell.find("a:v", ns)
    if value is None:
        return ""
    text = value.text or ""
    if cell.get("t") == "s" and text:
        return shared[int(text)]
    return text


def read_sheet_rows(xlsx_path: Path, sheet_name: str = "xl/worksheets/sheet1.xml") -> list[list[str]]:
    ns = {"a": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(xlsx_path) as zf:
        shared: list[str] = []
        if "xl/sharedStrings.xml" in zf.namelist():
            root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in root.findall("a:si", ns):
                shared.append("".join(t.text or "" for t in si.iter(f"{{{ns['a']}}}t")))

        root = ET.fromstring(zf.read(sheet_name))
        rows: list[list[str]] = []
        for row in root.findall(".//a:row", ns):
            values: list[str] = []
            for cell in row.findall("a:c", ns):
                values.append(cell_text(cell, shared, ns).strip())
            rows.append(values)
    return rows


def load_tasks(xlsx_path: Path) -> tuple[list[dict[str, str]], list[str]]:
    rows = read_sheet_rows(xlsx_path)
    headers = rows[0]
    tasks: list[dict[str, str]] = []
    for row in rows[1:]:
        for index, raw in enumerate(row):
            name = raw.strip()
            if not name or name in AREA_HEADERS:
                continue
            area = headers[index] if index < len(headers) else ""
            tasks.append({"area": area, "name": name})
    unique_names = sorted({task["name"] for task in tasks}, key=str.lower)
    return tasks, unique_names


def slugify(value: str) -> str:
    value = value.strip().lower()
    replacements = {
        "oxidised": "oxidized",
        "terrracotta": "terracotta",
        "bLock": "block",
        "lilypad": "lily pad",
        "&": "and",
    }
    for old, new in replacements.items():
        value = value.replace(old, new)
    value = re.sub(r"[^a-z0-9]+", "_", value)
    return re.sub(r"_+", "_", value).strip("_")


def material_key(path: Path) -> str:
    stem = path.stem
    if stem.endswith("_n") or stem.endswith("_s"):
        stem = stem[:-2]
    return path.with_name(stem).with_suffix(".png").as_posix()


def basename_key(material: str) -> str:
    return Path(material).stem


def build_index(texture_root: Path) -> tuple[dict[str, list[Path]], set[str]]:
    groups: dict[str, list[Path]] = defaultdict(list)
    all_files: set[str] = set()
    for png in texture_root.rglob("*.png"):
        rel = png.relative_to(texture_root)
        groups[material_key(rel)].append(png)
        all_files.add(rel.as_posix())
    return dict(groups), all_files


def candidate_aliases(name: str) -> list[str]:
    slug = slugify(name)
    aliases = [slug]
    if slug.startswith("block_of_"):
        aliases.append(f"{slug.removeprefix('block_of_')}_block")
    aliases.extend(ALIASES.get(slug, []))
    return list(dict.fromkeys(aliases))


def match_materials(name: str, groups: dict[str, list[Path]]) -> list[str]:
    aliases = candidate_aliases(name)
    keys = list(groups.keys())

    exact: list[str] = []
    for key in keys:
        base = basename_key(key)
        if base in aliases:
            exact.append(key)
    if exact:
        return sorted(exact)

    prefix: list[str] = []
    for key in keys:
        base = basename_key(key)
        if any(base.startswith(f"{alias}_") for alias in aliases):
            prefix.append(key)
    if prefix:
        return sorted(prefix)

    contains: list[str] = []
    for key in keys:
        base = basename_key(key)
        if any(alias in base for alias in aliases if len(alias) >= 6):
            contains.append(key)
    return sorted(contains)


def ensure_texture_dirs(folder: Path) -> None:
    for child in ("source_16", "substance", "export"):
        (folder / child).mkdir(parents=True, exist_ok=True)


def copy_group(texture_root: Path, output_root: Path, task_name: str, material: str, files: list[Path]) -> list[str]:
    folder = output_root / slugify(task_name)
    ensure_texture_dirs(folder)
    copied: list[str] = []
    for src in files:
        rel = src.relative_to(texture_root)
        dst = folder / "source_16" / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        copied.append(rel.as_posix())
    return copied


def write_manifest(output_root: Path, manifest_rows: list[dict[str, str]], unmatched: list[dict[str, str]]) -> None:
    output_root.mkdir(parents=True, exist_ok=True)
    with (output_root / "_manifest.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["task_name", "slug", "area_count", "matched_material", "copied_files"])
        writer.writeheader()
        writer.writerows(manifest_rows)
    with (output_root / "_unmatched.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["task_name", "slug", "aliases"])
        writer.writeheader()
        writer.writerows(unmatched)
    with (output_root / "_manifest.json").open("w", encoding="utf-8") as fh:
        json.dump({"matched": manifest_rows, "unmatched": unmatched}, fh, indent=2)


def archive_rest(texture_root: Path, archive_path: Path, copied_files: set[str]) -> int:
    archive_path.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in texture_root.rglob("*"):
            if not path.is_file():
                continue
            rel = path.relative_to(texture_root).as_posix()
            if rel in copied_files:
                continue
            zf.write(path, rel)
            count += 1
    return count


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--xlsx", type=Path, default=Path("planning/Nvidia_Build.xlsx"))
    parser.add_argument("--texture-root", type=Path, default=Path("source_packs/vanilla_mashup_pbr_16x/assets/minecraft/textures"))
    parser.add_argument("--output-root", type=Path, default=Path("work/texture_workset"))
    parser.add_argument("--archive-rest", type=Path, default=Path("archive/vanilla_mashup_pbr_16x_rest.zip"))
    args = parser.parse_args()

    tasks, unique_names = load_tasks(args.xlsx)
    area_counts = Counter(task["name"] for task in tasks)
    groups, _all_files = build_index(args.texture_root)

    manifest_rows: list[dict[str, str]] = []
    unmatched: list[dict[str, str]] = []
    copied_files: set[str] = set()

    for task_name in unique_names:
        matches = match_materials(task_name, groups)
        if not matches:
            unmatched.append({
                "task_name": task_name,
                "slug": slugify(task_name),
                "aliases": ";".join(candidate_aliases(task_name)),
            })
            ensure_texture_dirs(args.output_root / slugify(task_name))
            continue
        for material in matches:
            copied = copy_group(args.texture_root, args.output_root, task_name, material, groups[material])
            copied_files.update(copied)
            manifest_rows.append({
                "task_name": task_name,
                "slug": slugify(task_name),
                "area_count": str(area_counts[task_name]),
                "matched_material": material,
                "copied_files": ";".join(copied),
            })

    write_manifest(args.output_root, manifest_rows, unmatched)
    archived = archive_rest(args.texture_root, args.archive_rest, copied_files)

    print(f"tasks_total={len(tasks)}")
    print(f"tasks_unique={len(unique_names)}")
    print(f"matched_rows={len(manifest_rows)}")
    print(f"unmatched={len(unmatched)}")
    print(f"copied_files={len(copied_files)}")
    print(f"archived_rest_files={archived}")
    print(f"manifest={args.output_root / '_manifest.csv'}")
    print(f"unmatched_report={args.output_root / '_unmatched.csv'}")
    print(f"archive_rest={args.archive_rest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
