#!/usr/bin/env python3
"""Tile-pattern watermark for PREVIEW BUILDS ONLY.

Regenerates the preview copies inside one embedded preview build output
(built with `node preview/build.ts --with-media`) from the sibling print
copies in the same output, and bakes a repeating "ausmalwiese.de" tile
pattern into them. It never reads or writes the shared public content
directory for writing: the content dir is only used to read catalog.json
(the authoritative preview/print pairing) and, as a fallback, a print
file that is missing from the build output.

Design (approved mockup, 2026-12-30; stronger variant approved the
same day): many small "ausmalwiese.de" texts in a grid over the whole
preview, diagonal 28 degrees, brand ink RGB 16/40/77 at opacity 0.26,
which lands on grey value 199 over white (green channel). Proportions
scale with the image width: font ~3.5% of width, row step ~15% of
width, horizontal step = text width + ~9% of width, every second row
offset by half a step.

Usage:
    tile-watermark.py --root /path/to/build-output \
        --content /path/to/public [--only WORK_ID] [--jobs N] \
        [--cache-dir DIR]
"""

import argparse
import hashlib
import json
import math
import os
import shutil
import sys
from multiprocessing import Pool
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

TEXT = "ausmalwiese.de"
OPACITY = 0.26
ANGLE = 28
COLOR = (16, 40, 77)
FONT_RATIO = 0.035
ROW_STEP_RATIO = 0.15
GAP_RATIO = 0.09
WEBP_OPTIONS = {"format": "WEBP", "lossless": True, "quality": 100, "method": 4}
CACHE_VERSION = 1


def tile_mask(size: tuple[int, int]) -> Image.Image:
    """Full-coverage diagonal tile mask ('L', 0..255) for the given size."""
    width, height = size
    font_size = max(8, round(width * FONT_RATIO))
    font = ImageFont.load_default(size=font_size)
    probe = ImageDraw.Draw(Image.new("L", (1, 1)))
    text_width = math.ceil(probe.textlength(TEXT, font=font))
    step_x = text_width + round(width * GAP_RATIO)
    step_y = max(1, round(width * ROW_STEP_RATIO))
    side = math.ceil(math.hypot(width, height)) + 2 * max(step_x, step_y)
    layer = Image.new("L", (side, side), 0)
    draw = ImageDraw.Draw(layer)
    row = 0
    y = 0
    while y < side:
        offset = step_x // 2 if row % 2 else 0
        x = -step_x + offset
        while x < side:
            draw.text((x, y), TEXT, font=font, fill=255)
            x += step_x
        y += step_y
        row += 1
    layer = layer.rotate(ANGLE, resample=Image.Resampling.BICUBIC)
    left = (side - width) // 2
    top = (side - height) // 2
    return layer.crop((left, top, left + width, top + height))


def watermark(image: Image.Image) -> Image.Image:
    """Return a tile-watermarked copy without changing the supplied raster."""
    mask = tile_mask(image.size)
    overlay = Image.new("RGBA", image.size, COLOR + (0,))
    overlay.putalpha(mask.point(lambda value: round(value * OPACITY)))
    result = image.convert("RGBA")
    result.alpha_composite(overlay)
    return result


def cache_key(print_bytes: bytes, size: tuple[int, int]) -> str:
    """Content hash identifying one watermarked preview in the cache."""
    params = json.dumps(
        {
            "cache_version": CACHE_VERSION,
            "size": list(size),
            "text": TEXT,
            "opacity": OPACITY,
            "angle": ANGLE,
            "color": list(COLOR),
            "font_ratio": FONT_RATIO,
            "row_step_ratio": ROW_STEP_RATIO,
            "gap_ratio": GAP_RATIO,
            "webp_options": WEBP_OPTIONS,
        },
        sort_keys=True,
    ).encode("utf-8")
    digest = hashlib.sha256()
    digest.update(params)
    digest.update(b"\0")
    digest.update(print_bytes)
    return digest.hexdigest()


def process(task: tuple[str, str, str]) -> tuple[str, bool]:
    preview_path, print_path = Path(task[0]), Path(task[1])
    cache_dir = Path(task[2]) if task[2] else None
    with Image.open(preview_path) as preview:
        size = preview.size
    mode = preview_path.stat().st_mode & 0o7777
    cache_file = None
    if cache_dir is not None:
        try:
            cache_file = cache_dir / (cache_key(print_path.read_bytes(), size) + ".webp")
            if cache_file.exists():
                tmp = preview_path.with_name(preview_path.name + ".tmp")
                shutil.copyfile(cache_file, tmp)
                os.chmod(tmp, mode)
                os.replace(tmp, preview_path)
                return str(preview_path), True
        except Exception:
            pass  # A broken cache entry must not fail the build: recompute.
    with Image.open(print_path) as printable:
        base = printable.convert("RGB").resize(size, Image.Resampling.LANCZOS)
    branded = watermark(base)
    tmp = preview_path.with_name(preview_path.name + ".tmp")
    branded.save(tmp, **WEBP_OPTIONS)
    os.chmod(tmp, mode)
    os.replace(tmp, preview_path)
    if cache_dir is not None and cache_file is not None:
        try:
            cache_dir.mkdir(parents=True, exist_ok=True)
            cache_tmp = cache_dir / (cache_file.name + f".tmp{os.getpid()}")
            shutil.copyfile(preview_path, cache_tmp)
            os.replace(cache_tmp, cache_file)
        except Exception:
            pass  # Caching is best-effort only.
    return str(preview_path), False


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, help="embedded preview build output dir")
    parser.add_argument("--content", required=True, help="public content dir (catalog source, read-only)")
    parser.add_argument("--only", help="process a single work id")
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--cache-dir", help="optional content-hash cache dir for watermarked previews")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    content = Path(args.content).resolve()
    if root == content or str(root).startswith(str(content) + os.sep):
        print("REFUSED: --root must not be the content dir or inside it", file=sys.stderr)
        return 2
    catalog = json.loads((content / "catalog.json").read_text(encoding="utf-8"))

    tasks: list[tuple[str, str, str]] = []
    skipped: list[str] = []
    for work in catalog:
        if args.only and work["id"] != args.only:
            continue
        pairs = (
            [(p["preview"], p["print"]) for p in work["pages"]]
            if work.get("pages")
            else [(work["preview"], work["print"])]
        )
        for preview_rel, print_rel in pairs:
            target = root / preview_rel.lstrip("/")
            if not target.exists():
                skipped.append(f"{work['id']} {preview_rel}: preview copy missing in build output")
                continue
            source = root / print_rel.lstrip("/")
            if not source.exists():
                source = content / print_rel.lstrip("/")
            if not source.exists():
                skipped.append(f"{work['id']} {preview_rel}: no clean print source")
                continue
            tasks.append((str(target), str(source), args.cache_dir or ""))

    done = []
    if tasks:
        with Pool(args.jobs) as pool:
            for result in pool.imap_unordered(process, tasks, chunksize=8):
                done.append(result)
    cached = sum(1 for _, was_cached in done if was_cached)
    print(f"processed={len(done)} skipped={len(skipped)} cached={cached} computed={len(done) - cached}")
    for line in skipped:
        print("SKIP:", line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
