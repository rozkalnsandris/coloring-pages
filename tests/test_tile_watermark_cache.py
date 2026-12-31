"""tile-watermark.py --cache-dir: second run hits the cache, changed print misses."""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "preview/tools/tile-watermark.py"
SIZE = (240, 320)


def write_fixture(base: Path, print_color=(255, 255, 255)):
    """One work: catalog in content/, clean preview + print copies in root/."""
    content = base / "content"
    root = base / "root"
    media = root / "media" / "123"
    media.mkdir(parents=True)
    content.mkdir(parents=True)
    (content / "catalog.json").write_text(
        json.dumps([{"id": "123", "preview": "/media/123/preview.webp",
                     "print": "/media/123/print.png"}]),
        encoding="utf-8",
    )
    Image.new("RGB", SIZE, print_color).save(media / "print.png")
    clean_preview = media / "preview.webp"
    Image.new("RGB", SIZE, (255, 255, 255)).save(clean_preview, "WEBP", lossless=True)
    return root, content, clean_preview


class TileWatermarkCacheTests(unittest.TestCase):
    def run_tool(self, root, content, cache):
        out = subprocess.run(
            [sys.executable, str(TOOL), "--root", str(root), "--content", str(content),
             "--cache-dir", str(cache), "--jobs", "1"],
            capture_output=True, text=True, check=True,
        ).stdout
        summary = re.search(r"processed=(\d+) skipped=(\d+) cached=(\d+) computed=(\d+)", out)
        self.assertIsNotNone(summary, out)
        processed, skipped, cached, computed = (int(g) for g in summary.groups())
        self.assertEqual((processed, skipped), (1, 0))
        return cached, computed

    def test_second_run_hits_cache_and_changed_print_misses(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            root, content, preview = write_fixture(base)
            cache = base / "cache"
            clean_bytes = preview.read_bytes()

            cached, computed = self.run_tool(root, content, cache)
            self.assertEqual((cached, computed), (0, 1))
            first_bytes = preview.read_bytes()
            self.assertNotEqual(first_bytes, clean_bytes)  # watermark was baked in
            self.assertEqual(len(list(cache.glob("*.webp"))), 1)

            # Fresh build output (clean preview copy again): cache hit, same bytes.
            Image.new("RGB", SIZE, (255, 255, 255)).save(preview, "WEBP", lossless=True)
            cached, computed = self.run_tool(root, content, cache)
            self.assertEqual((cached, computed), (1, 0))
            self.assertEqual(preview.read_bytes(), first_bytes)

            # Changed print source: no cache hit.
            Image.new("RGB", SIZE, (200, 200, 200)).save(root / "media" / "123" / "print.png")
            Image.new("RGB", SIZE, (255, 255, 255)).save(preview, "WEBP", lossless=True)
            cached, computed = self.run_tool(root, content, cache)
            self.assertEqual((cached, computed), (0, 1))
            self.assertNotEqual(preview.read_bytes(), first_bytes)


if __name__ == "__main__":
    unittest.main()
