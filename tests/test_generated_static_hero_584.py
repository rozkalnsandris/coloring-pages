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
    "fahrzeuge.html": "3af9a70f5d919ea91c2eab88728ab324c5890aa1",
    "herbst.html": "5ffc43b28a7ff7d9d254eb33489a4d87a5b0bf8b",
    "halloween.html": "4b1545c22588f81c4dc85cad42c90af38a3ae822",
    "weihnachten.html": "f2008c1f657e23e201d008a748bb47b3bd11dd09",
    "winter.html": "fc100de2d60449c2b0ff97de36c27958b5367236",
    "advent.html": "4baa74a392d43baa937c0ef92e7b7d45f4289bf8",
    "sommer.html": "5d2abb0c387dfa672b492c62ef09c0d28ddca92f",
    "fruehling.html": "265ec21f08998368ee1378c44713b5dc1b95a975",
    "ostern.html": "b727e0d96328a666f27198cc71f1dee31da002fa",
    "blumen.html": "10997301975958901f2b4d1c8c7209ee54cc781b",
    "sport.html": "5b5ec25c237c19d656c139427e22d278cc7dbd25",
    "einhoerner.html": "aa17c0f2ce8558766427fa9ea14d7afaefbdf2b8",
    "dinosaurier.html": "f0d0e02d86480066b1920fafec770f7a70a4f4f8",
    "bauernhof.html": "d90792fb7302f360035e79eed096a6a01237bbc4",
    "obst.html": "60b48e176dc0355bfd30a1b273dfb4aa30e167d5",
    "gemuese.html": "b8987112dd0dca16ecb9f9958f460428a632eca4",
    "meerestiere.html": "90abed536864eec5bf088053f220e616b668d6d0",
    "weltraum.html": "4c189ad822f399f1a77bcab1645894dd1b7910f7",
    "zahlen-lernen.html": "03e5e21de1946b0ad2816f4f794ce89cc71de60f",
    "wildtiere.html": "9ae6b910fca2deb0091dc83d95ba0bbba1ebda6a",
    "buchstaben.html": "c78dfce415364b500df99f57a99a5c42a414808d",
    "sankt-martin.html": "a76f9fb2d922ebb4662c2b15c78ebf62dc62557e",
    "menschen.html": "3c1a0a80e8b7780552b42b790e14be95f1e994a5",
    "haustiere.html": "b7f6829ec744ab38c74261c4c65ed862779e122a",
    "blockwelt.html": "e3d7f7a3088fd1fdb36eb614e3147056f9e0f005",
    "berufe.html": "49db4bddf2208be7f241a4f0477477e3314786ad",
    "ausschneiden.html": "35ee780c6e8037a99ea63cd742ce7496d5b5bae4",
    "tanzen.html": "d5b15d1ff23fc80066ee6938b8412516f5141f7d",
    "autos.html": "e9306fab208d84f5d8a6a199749ab419049b408a",
    "drachen.html": "a5979b0c5212a7e6ffae5e1473c836932c13d464",
    "baufahrzeuge.html": "ab6b90707269ff9c011ca81c2fa61abb2160b417",
    "deutschland.html": "364e630fb6c680c3790876bff4b6d1b99f695d67",
    "babys.html": "de1e20ef3ddad0dea2ca575f74dd9aa03afc8f3d",
    "maerchen.html": "582a64660996b87d67ebc207c9b4e3363d5f22f8",
    "wetter.html": "5501658a813baafabc6f66df6edf6ae061b3fea6",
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
            (("categories", "fahrzeuge"), ("topics", "herbst"), ("topics", "halloween"), ("topics", "weihnachten"), ("topics", "winter"), ("topics", "advent"), ("topics", "sommer"), ("topics", "fruehling"), ("topics", "ostern"), ("topics", "blumen"), ("topics", "sport"), ("topics", "einhoerner"), ("topics", "dinosaurier"), ("topics", "bauernhof"), ("topics", "obst"), ("topics", "gemuese"), ("topics", "meerestiere"), ("topics", "weltraum"), ("topics", "zahlen-lernen"), ("topics", "wildtiere"), ("topics", "buchstaben"), ("topics", "sankt-martin"), ("topics", "menschen"), ("topics", "haustiere"), ("topics", "blockwelt"), ("topics", "berufe"), ("topics", "ausschneiden"), ("topics", "tanzen"), ("topics", "autos"), ("topics", "drachen"), ("topics", "baufahrzeuge"), ("topics", "deutschland"), ("topics", "babys"), ("topics", "maerchen"), ("topics", "wetter")),
        )
        self.assertEqual(set(self.manifest["categories"]), {"fahrzeuge"})
        self.assertEqual(set(self.manifest["topics"]), {"herbst", "bauernhof", "weihnachten", "dinosaurier", "weltraum", "blumen", "meerestiere", "sport", "einhoerner", "winter", "advent", "obst", "gemuese", "fasching", "fruehling", "ostern", "muttertag", "sommer", "halloween", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge", "deutschland", "babys", "maerchen", "wetter"})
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
        self.assertTrue((ROOT / "deutschland.html").exists())


if __name__ == "__main__":
    unittest.main()
