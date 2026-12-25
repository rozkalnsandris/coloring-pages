"""#584: strict source-generated static Hero art, preserving indexed initial HTML."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from render_landing_hero_static import (  # noqa: E402
    TARGETS, build_pages, image_fragment, marker, render_page,
    ManifestValidationError,
)

# Git blob SHA-1 of each reviewed, pre-marker source HTML at main before #584.
ORIGINAL_BLOBS = {
    "fahrzeuge.html": "60dcd197bb7dd48f22a40ce3f9731186ebd23386",
    "herbst.html": "421983d5549ae109df9c1db5f256417d59e6b9a2",
    "halloween.html": "65ab51b101c67751132df1d4114c3185e49fbf58",
    "weihnachten.html": "fc4682e4e2ef7e281b74b1dd498da2d008aae588",
    "winter.html": "7c4941d7ca46f30d527d03a0357c1acb6b3fa7dc",
    "advent.html": "6f89c7cbbc88844d192269ed48a8399268bccf48",
    "sommer.html": "c611f232468988ab72ba9e64f77c18ef1951b825",
    "fruehling.html": "00929ad54397cb8be77c4335c654d198e368b39d",
    "ostern.html": "34e9a32babf03b381f5f01fea82f26cbc2591eb5",
    "blumen.html": "485ec25e471be39b6af07f6caf6b9950512bc2e0",
    "sport.html": "61843b53d80bed122671dac6822b70efd0e8360c",
    "einhoerner.html": "f498cae66cbfa80ea986fb6c5ff5a0493d5a6176",
    "dinosaurier.html": "46a09336bfe3d56dedaa2fe3890e8e33965531f4",
    "bauernhof.html": "a983a92552b097723bcbe14fb2188b2169b11318",
    "obst.html": "6f379f36cdfef92f90a0fa424c2e638dca08d017",
    "gemuese.html": "a730f9673aab75d515bfd1ed7127f3cae60ca3f4",
    "meerestiere.html": "70e7d89102e1c1f64011ddaab78d1e9ce216a2b1",
    "weltraum.html": "f576bf8faa6595277bd4511136d11f61a15d7e2b",
    "zahlen-lernen.html": "7b0f3cbcb6a3a4ff239f116077c479ebae91df2c",
    "wildtiere.html": "8d41e50fc29e80bacb35c334d64945787c13aafd",
    "buchstaben.html": "3d05b10c4a5d71fd6ca2f810472334c4b0eec25e",
    "sankt-martin.html": "3d3de5c2599cb8ea6b23a4050b63ed45dfb53fff",
    "menschen.html": "5bf49649238463a56d16a58f44483a50901e6d96",
    "haustiere.html": "7f77ad5350284c45adba5ab4eed0f85cd0723529",
    "blockwelt.html": "3987d43b699d5642bd3745f78c4e1dcd8022b454",
    "berufe.html": "5ff50e4724929333aa8b6bdd971a3f33b13274cb",
    "ausschneiden.html": "e64b268abddc5b39d86609a9d8bc9a36516df3b1",
    "tanzen.html": "95ad86407f66b1db0d0f811b83b59a8ab1d3c31b",
    "autos.html": "5ba055f38974f2fca95b7e965a97b342a4312e9c",
    "drachen.html": "48fb03ffff6801f6fec262506bbe1d6baa2967ef",
}


class GeneratedStaticHero584Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(
            (ROOT / "metadata/landing-hero.v1.json").read_text(encoding="utf-8")
        )

    def test_generated_html_matches_exact_validated_art(self):
        pages = build_pages(ROOT)
        self.assertEqual(set(pages), set(ORIGINAL_BLOBS))
        for namespace, slug, filename, wrapper in TARGETS:
            with self.subTest(filename=filename):
                page = (ROOT / filename).read_text(encoding="utf-8")
                record = self.manifest[namespace][slug]
                self.assertEqual(pages[filename], page)
                self.assertIn(image_fragment(record), page)
                self.assertEqual(page.count(marker(namespace, slug, "start")), 1)
                self.assertEqual(page.count(marker(namespace, slug, "end")), 1)
                self.assertIn(wrapper, page)

    def test_cli_check_is_read_only(self):
        targets = [ROOT / filename for _, _, filename, _ in TARGETS]
        before = [hashlib.sha256(path.read_bytes()).hexdigest() for path in targets]
        result = subprocess.run(
            [sys.executable, "tools/render_landing_hero_static.py", "--check"],
            cwd=ROOT, capture_output=True, text=True, timeout=20, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("matches reviewed manifest", result.stdout)
        after = [hashlib.sha256(path.read_bytes()).hexdigest() for path in targets]
        self.assertEqual(before, after)

    def test_missing_duplicate_moved_and_stale_fragments_fail(self):
        for namespace, slug, filename, wrapper in TARGETS:
            page = (ROOT / filename).read_text(encoding="utf-8")
            record = self.manifest[namespace][slug]
            start = marker(namespace, slug, "start")
            end = marker(namespace, slug, "end")
            for altered in (
                page.replace(start, "", 1),
                page.replace(end, "", 1),
                page.replace(start, start + start, 1),
                page.replace(start, "", 1).replace(wrapper, wrapper + start, 1)
                    .replace(end, end + start, 1),
                page.replace(wrapper, wrapper + wrapper, 1),
            ):
                with self.subTest(filename=filename), self.assertRaises(
                    ManifestValidationError
                ):
                    render_page(altered, namespace, slug, record, wrapper)
            stale = page.replace('fetchpriority="high"', 'fetchpriority="low"', 1)
            self.assertNotEqual(
                render_page(stale, namespace, slug, record, wrapper), stale
            )

    def test_stripping_only_markers_restores_original_html_bytes(self):
        for namespace, slug, filename, _ in TARGETS:
            page = (ROOT / filename).read_text(encoding="utf-8")
            self.assertEqual(page.count("<!-- landing-hero:"), 2)
            stripped = page.replace(marker(namespace, slug, "start"), "", 1)
            stripped = stripped.replace(marker(namespace, slug, "end"), "", 1)
            data = stripped.encode("utf-8")
            git_blob = b"blob " + str(len(data)).encode("ascii") + b"\x00" + data
            self.assertEqual(
                hashlib.sha1(git_blob).hexdigest(), ORIGINAL_BLOBS[filename]
            )
            self.assertEqual(page.count('<h1 id="category-title">'), 1)
            self.assertIn(f'canonical" href="https://ausmalwiese.de/{slug}"', page)
        self.assertEqual(
            (ROOT / "herbst.html").read_text(encoding="utf-8").count(
                '<article class="coloring-card">'
            ), 6
        )

    def test_no_new_routes_topics_or_binary_assets(self):
        self.assertEqual(
            tuple((ns, slug) for ns, slug, _, _ in TARGETS),
            (("categories", "fahrzeuge"), ("topics", "herbst"), ("topics", "halloween"), ("topics", "weihnachten"), ("topics", "winter"), ("topics", "advent"), ("topics", "sommer"), ("topics", "fruehling"), ("topics", "ostern"), ("topics", "blumen"), ("topics", "sport"), ("topics", "einhoerner"), ("topics", "dinosaurier"), ("topics", "bauernhof"), ("topics", "obst"), ("topics", "gemuese"), ("topics", "meerestiere"), ("topics", "weltraum"), ("topics", "zahlen-lernen"), ("topics", "wildtiere"), ("topics", "buchstaben"), ("topics", "sankt-martin"), ("topics", "menschen"), ("topics", "haustiere"), ("topics", "blockwelt"), ("topics", "berufe"), ("topics", "ausschneiden"), ("topics", "tanzen"), ("topics", "autos"), ("topics", "drachen")),
        )
        self.assertEqual(set(self.manifest["categories"]), {"fahrzeuge"})
        self.assertEqual(set(self.manifest["topics"]), {"herbst", "bauernhof", "weihnachten", "dinosaurier", "weltraum", "blumen", "meerestiere", "sport", "einhoerner", "winter", "advent", "obst", "gemuese", "fasching", "fruehling", "ostern", "muttertag", "sommer", "halloween", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen"})
        self.assertTrue((ROOT / "bauernhof.html").exists())
        self.assertTrue((ROOT / "weihnachten.html").exists())
        self.assertTrue((ROOT / "dinosaurier.html").exists())
        self.assertTrue((ROOT / "weltraum.html").exists())
        self.assertTrue((ROOT / "blumen.html").exists())
        self.assertTrue((ROOT / "meerestiere.html").exists())
        self.assertTrue((ROOT / "sport.html").exists())
        self.assertTrue((ROOT / "einhoerner.html").exists())
        self.assertTrue((ROOT / "winter.html").exists())
        self.assertTrue((ROOT / "advent.html").exists())
        self.assertTrue((ROOT / "obst.html").exists())
        self.assertTrue((ROOT / "gemuese.html").exists())
        self.assertFalse((ROOT / "fasching.html").exists())
        self.assertTrue((ROOT / "fruehling.html").exists())
        self.assertTrue((ROOT / "ostern.html").exists())
        self.assertFalse((ROOT / "muttertag.html").exists())
        self.assertTrue((ROOT / "sommer.html").exists())
        self.assertTrue((ROOT / "halloween.html").exists())
        self.assertTrue((ROOT / "zahlen-lernen.html").exists())
        self.assertTrue((ROOT / "tanzen.html").exists())
        self.assertTrue((ROOT / "autos.html").exists())
        self.assertTrue((ROOT / "drachen.html").exists())


if __name__ == "__main__":
    unittest.main()
