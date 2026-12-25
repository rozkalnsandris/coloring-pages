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
    "herbst.html": "33f8abd55bc66f4ad8bfc57b5e274e1e9391f816",
    "halloween.html": "b551b6cc967f0327d0dc9d2eca76439d0c519a10",
    "weihnachten.html": "af77ffe10ed75948fc0d6137ac7e9f76816c25f2",
    "winter.html": "d781eaa68d9e4d265fb268e32c4ec9f50e5f78ba",
    "advent.html": "5f28f423326d028aa69e8a4208716e06d9002fc2",
    "sommer.html": "3c0f356285a25ca1ffe9e4af6697c7b8058c4b71",
    "fruehling.html": "1388aea090fb7857dbd0e7abef64fd6cd2c6e5d6",
    "ostern.html": "24a49243a25258fd318d24b3a840fccb0571b9ea",
    "blumen.html": "e7ad532702f055c80b2c017b6175ca6df0396dac",
    "sport.html": "fddc7712bd8f4bacddb85c485b67cdd3ee6a430f",
    "einhoerner.html": "32c9ae6cfe260240f02f205a489f275b201859f9",
    "dinosaurier.html": "3da7125e73963913061e8e638b595c074eaabf2f",
    "bauernhof.html": "c8e330f67fcab26d9aaf988d60076345a108323a",
    "obst.html": "b3e1352fe5fd9f14b97a118aaee69bc9abcfe221",
    "gemuese.html": "fdf72722840f417349fad2c174d515bdf97c3de7",
    "meerestiere.html": "2099d119bc1e36e952c2bc4f7d1addf9c8b6c019",
    "weltraum.html": "5d11568f32e084f799105b2065d99469bad41455",
    "zahlen-lernen.html": "8d5daa516c8de31174b186633aa23dd9553cf1b7",
    "wildtiere.html": "1a99f56f8b200ebc8679baf29d88574e44244b44",
    "buchstaben.html": "b8be2552d1895848ca6c95f58ce906381b152f97",
    "sankt-martin.html": "273f2677effa13472b9b4d0c318b0fc43b4469da",
    "menschen.html": "84777f5935b22bcf1dc04d67ff5a18017d2006a0",
    "haustiere.html": "72af7d103efd2da8e22e2eab172ee47fdfa8528f",
    "blockwelt.html": "965127681ba345feaa007d8a9b7816800ca88816",
    "berufe.html": "a57934662a3080d910f40ebabad7c4cb2590ecbf",
    "ausschneiden.html": "3b9762814fda569a47728e19bf612f4b4f11c943",
    "tanzen.html": "95b4328fd6311c5301a29574d4d8628f0c6640c0",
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
            (("categories", "fahrzeuge"), ("topics", "herbst"), ("topics", "halloween"), ("topics", "weihnachten"), ("topics", "winter"), ("topics", "advent"), ("topics", "sommer"), ("topics", "fruehling"), ("topics", "ostern"), ("topics", "blumen"), ("topics", "sport"), ("topics", "einhoerner"), ("topics", "dinosaurier"), ("topics", "bauernhof"), ("topics", "obst"), ("topics", "gemuese"), ("topics", "meerestiere"), ("topics", "weltraum"), ("topics", "zahlen-lernen"), ("topics", "wildtiere"), ("topics", "buchstaben"), ("topics", "sankt-martin"), ("topics", "menschen"), ("topics", "haustiere"), ("topics", "blockwelt"), ("topics", "berufe"), ("topics", "ausschneiden"), ("topics", "tanzen")),
        )
        self.assertEqual(set(self.manifest["categories"]), {"fahrzeuge"})
        self.assertEqual(set(self.manifest["topics"]), {"herbst", "bauernhof", "weihnachten", "dinosaurier", "weltraum", "blumen", "meerestiere", "sport", "einhoerner", "winter", "advent", "obst", "gemuese", "fasching", "fruehling", "ostern", "muttertag", "sommer", "halloween", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen"})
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


if __name__ == "__main__":
    unittest.main()
