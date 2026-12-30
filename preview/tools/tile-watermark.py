#!/usr/bin/env python3
"""Tile-pattern watermark for PREVIEW BUILDS ONLY.

Regenerates the preview copies inside one embedded preview build output
(built with `node preview/build.ts --with-media`) from the sibling print
copies in the same output, and bakes a repeating "ausmalwiese.de" tile
pattern into them. The thumbnail copies in the same output are branded
in place instead: source thumbnails are unwatermarked by design, so the
pattern is applied to the build copy's own raster and its content and
crop are preserved exactly. It never reads or writes the shared public
content directory for writing: the content dir is only used to read
catalog.json (the authoritative preview/print pairing) and, as a
fallback, a print file that is missing from the build output.

Design (approved mockup, 2026-12-30; stronger variant approved the
same day): many small "ausmalwiese.de" texts in a grid over the whole
preview, diagonal 28 degrees, brand ink RGB 16/40/77 at opacity 0.26,
which lands on grey value 199 over white (green channel). Proportions
scale with the image width: font ~3.5% of width, row step ~15% of
width, horizontal step = text width + ~9% of width, every second row
offset by half a step.

Usage:
    tile-watermark.py --root /path/to/build-output \
        --content /path/to/public [--only WORK_ID] [--jobs N]
"""

import argparse
import json
import math
import os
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


def process_thumb(task: str) -> str:
    thumb_path = Path(task)
    with Image.open(thumb_path) as thumb:
        thumb.load()
        branded = watermark(thumb)
    tmp = thumb_path.with_name(thumb_path.name + ".tmp")
    branded.save(tmp, **WEBP_OPTIONS)
    os.chmod(tmp, thumb_path.stat().st_mode & 0o7777)
    os.replace(tmp, thumb_path)
    return str(thumb_path)


def process(task: tuple[str, str]) -> str:
    preview_path, print_path = Path(task[0]), Path(task[1])
    with Image.open(preview_path) as preview:
        size = preview.size
    with Image.open(print_path) as printable:
        base = printable.convert("RGB").resize(size, Image.Resampling.LANCZOS)
    branded = watermark(base)
    tmp = preview_path.with_name(preview_path.name + ".tmp")
    branded.save(tmp, **WEBP_OPTIONS)
    os.chmod(tmp, preview_path.stat().st_mode & 0o7777)
    os.replace(tmp, preview_path)
    return str(preview_path)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, help="embedded preview build output dir")
    parser.add_argument("--content", required=True, help="public content dir (catalog source, read-only)")
    parser.add_argument("--only", help="process a single work id")
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()

    root = Path(args.root).resolve()
    content = Path(args.content).resolve()
    if root == content or str(root).startswith(str(content) + os.sep):
        print("REFUSED: --root must not be the content dir or inside it", file=sys.stderr)
        return 2
    catalog = json.loads((content / "catalog.json").read_text(encoding="utf-8"))

    tasks: list[tuple[str, str]] = []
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
            tasks.append((str(target), str(source)))

    thumb_tasks: list[str] = []
    thumb_skipped: list[str] = []
    for work in catalog:
        if args.only and work["id"] != args.only:
            continue
        thumb_rel = work.get("thumb")
        if not thumb_rel:
            thumb_skipped.append(f"{work['id']}: no thumb in catalog")
            continue
        target = root / thumb_rel.lstrip("/")
        if not target.exists():
            thumb_skipped.append(f"{work['id']} {thumb_rel}: thumb copy missing in build output")
            continue
        thumb_tasks.append(str(target))

    done = []
    if tasks:
        with Pool(args.jobs) as pool:
            for result in pool.imap_unordered(process, tasks, chunksize=8):
                done.append(result)
    thumbs_done = []
    if thumb_tasks:
        with Pool(args.jobs) as pool:
            for result in pool.imap_unordered(process_thumb, thumb_tasks, chunksize=8):
                thumbs_done.append(result)
    print(f"processed={len(done)} skipped={len(skipped)}")
    print(f"thumbs_processed={len(thumbs_done)} thumbs_skipped={len(thumb_skipped)}")
    for line in skipped:
        print("SKIP:", line)
    for line in thumb_skipped:
        print("SKIP:", line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
