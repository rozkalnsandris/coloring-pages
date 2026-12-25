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
    "herbst.html": "a9ad8d0e915e62445eab7a108dcaf5e4274afd4f",
    "halloween.html": "cd268ec80a21746f085f34875e10da5b7173de8e",
    "weihnachten.html": "d746c79de8c23ebbaa4e890a3b2a4fa87e9f566b",
    "winter.html": "a26a90dc2aa8634f7f05d31959728d4823f9cd55",
    "advent.html": "58e567670e5596dd0b7f3fd88414bb38a65a06d1",
    "sommer.html": "237d8548729db2490646d8992792fb65d8c47923",
    "fruehling.html": "5678e059ac2af2ff5786473c346cd8a1bfe2883d",
    "ostern.html": "905ab2f05af8ad38a50eddf9da3a513fc23905f0",
    "blumen.html": "8ca154b0f9000015145029c21f66618a2d9c10e5",
    "sport.html": "e78b376fb0727fd7f7820e6f533bac1ce5355ebe",
    "einhoerner.html": "378fe356775860991451b9679c4f2317b3b3c95f",
    "dinosaurier.html": "4e02e5227f6226b2361ab25bf2d9ca406ed88010",
    "bauernhof.html": "587fe71f0739b6b7b8736d33f85d41c3cda0c98b",
    "obst.html": "2bbd3e1bf3dfa0eaea519f4bf41b273712869ada",
    "gemuese.html": "98ba1c879929a2b72ce4f29fb2810c5487343cff",
    "meerestiere.html": "e01298a2996abb764bd78dceeedf8f6c715d0520",
    "weltraum.html": "26cc5ec83ddd1ff55bf2fb732b0769a5e240d77b",
    "zahlen-lernen.html": "94b0f523aa20987c663f55fb2033547debc276b2",
    "wildtiere.html": "1e94ac49798edf3e356eb0d4dbd55e76a2283def",
    "buchstaben.html": "ed7470ce5ade33eabdcb08d990ceb03592bb7dac",
    "sankt-martin.html": "2ee510bce93c46b73fcc1991ad91b98bf4981bc5",
    "menschen.html": "d84e5887ba25c79f9e1b16e6809aada9c00fc3af",
    "haustiere.html": "740ce16875c1719a0fc21809cb5628bba150cbb4",
    "blockwelt.html": "0b23ae62cf3c589869a8225f19a38bcaacc24073",
    "berufe.html": "f2e7e48a58faaccec79bdec489c78b933952f0f7",
    "ausschneiden.html": "5bf1699780965056228da270fcb4490872336733",
    "tanzen.html": "723d662c8124a965488ce402d70d8ff4a3750fe6",
    "autos.html": "95c838191b18c4d4f87429b3b7739be056f95847",
    "drachen.html": "403ceafd7ca49e26c4410d78f7b9d1eb732db414",
    "baufahrzeuge.html": "f1ca2136e63342b665cc636337d6101c6098c081",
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
            (("categories", "fahrzeuge"), ("topics", "herbst"), ("topics", "halloween"), ("topics", "weihnachten"), ("topics", "winter"), ("topics", "advent"), ("topics", "sommer"), ("topics", "fruehling"), ("topics", "ostern"), ("topics", "blumen"), ("topics", "sport"), ("topics", "einhoerner"), ("topics", "dinosaurier"), ("topics", "bauernhof"), ("topics", "obst"), ("topics", "gemuese"), ("topics", "meerestiere"), ("topics", "weltraum"), ("topics", "zahlen-lernen"), ("topics", "wildtiere"), ("topics", "buchstaben"), ("topics", "sankt-martin"), ("topics", "menschen"), ("topics", "haustiere"), ("topics", "blockwelt"), ("topics", "berufe"), ("topics", "ausschneiden"), ("topics", "tanzen"), ("topics", "autos"), ("topics", "drachen"), ("topics", "baufahrzeuge")),
        )
        self.assertEqual(set(self.manifest["categories"]), {"fahrzeuge"})
        self.assertEqual(set(self.manifest["topics"]), {"herbst", "bauernhof", "weihnachten", "dinosaurier", "weltraum", "blumen", "meerestiere", "sport", "einhoerner", "winter", "advent", "obst", "gemuese", "fasching", "fruehling", "ostern", "muttertag", "sommer", "halloween", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge"})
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
        self.assertTrue((ROOT / "baufahrzeuge.html").exists())


if __name__ == "__main__":
    unittest.main()
