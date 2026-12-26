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
    "herbst.html": "15984babe26dc59ecf0ad03858b80b926cbcc2d5",
    "halloween.html": "75aecbb55cfd66427a4dc26a1187d41b805ddbb8",
    "weihnachten.html": "19e8a4d7095d0c8ad6b004979472a12473012ecd",
    "winter.html": "ee384d19d2895c1591da85a05b4dc6e5697c1318",
    "advent.html": "27ff6dc1b395879929d168f88f463b36daac1d0f",
    "sommer.html": "0c781d04979568bc63d92f5bb4c03329b8208593",
    "fruehling.html": "e599c8354f945ea271338ff27899d02c23a2aeba",
    "ostern.html": "1cf2f3263ab94cc9bfdd0986db349a1802532c12",
    "blumen.html": "d5aa7b4ea2cc2ba224dd63e403c2c0cdf1f7bbc2",
    "sport.html": "ab1e725244ab2bfbcf1193f7a0a918f906da1ab7",
    "einhoerner.html": "9daf28863757b0b0a925f50ad39e7f29d44990b0",
    "dinosaurier.html": "fe786b886a44fc82101bc4f8bee17451b4f4bf9d",
    "bauernhof.html": "6366c66cbce203665c6c3e125161da58d81e58e9",
    "obst.html": "3204a09cb41473dc9da08f2452b2d38c0e08b6c7",
    "gemuese.html": "cc8216ad6a5c4d5861e74a8c851c7fc2e834bc14",
    "meerestiere.html": "178a2afe62f60f4dbe09df2a9e4934414c2d0131",
    "weltraum.html": "93cfcde3de75f910891488232c15e74b4983fca8",
    "zahlen-lernen.html": "c9e6e8ff462a9938e0067430c0be1e003e944a16",
    "wildtiere.html": "2d351b886df1f867b9fe4a60d6194fc0b98ac734",
    "buchstaben.html": "68db2a765f29d172429a77166740b6987f58223d",
    "sankt-martin.html": "150bab2d8ae74be40b3d0e501c3665531e8d52d8",
    "menschen.html": "aa7c31301aed16bb420900b90645028a77533c9f",
    "haustiere.html": "9d36e059840a758901565742d54ec5177c99a354",
    "blockwelt.html": "50a22275148d0ca7d1cd4f3a916485fa2b0e827f",
    "berufe.html": "c3bb073eefd0122755ddacd29a4cbf60a1f6543e",
    "ausschneiden.html": "0b4fb8752f1607e32e7edd9e83dc6b02ece39d80",
    "tanzen.html": "36a6716ce5bfebca55e0d8308f59aad7b4496d94",
    "autos.html": "5071ea4081e800a06a047dfcbd3a7f5c71f48eb9",
    "drachen.html": "ccf509a5de93efc0751aa74fe1b34525194e6768",
    "baufahrzeuge.html": "717bb4c11f3eda003ff0e9e0b75d79b95f278460",
    "deutschland.html": "8c6ba563d6a4691c21455b6811a229aefe5c159e",
    "babys.html": "79102e075b9383784069430fb4097280cb39319d",
    "maerchen.html": "90be38a8908dbca010dd6fd9733ae7d20fb5eecd",
    "wetter.html": "450ad53862984694a25cdd141c5a309487e71ca1",

    "einsatzfahrzeuge.html": "b01a5ffcc7ff155cc8d5e00b6dd138ea42f15d56",
    "verkehrsmittel.html": "2e91914c2f85e64747b6a6f0b873ccfb8d014f6a",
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
            (("categories", "fahrzeuge"), ("topics", "herbst"), ("topics", "halloween"), ("topics", "weihnachten"), ("topics", "winter"), ("topics", "advent"), ("topics", "sommer"), ("topics", "fruehling"), ("topics", "ostern"), ("topics", "blumen"), ("topics", "sport"), ("topics", "einhoerner"), ("topics", "dinosaurier"), ("topics", "bauernhof"), ("topics", "obst"), ("topics", "gemuese"), ("topics", "meerestiere"), ("topics", "weltraum"), ("topics", "zahlen-lernen"), ("topics", "wildtiere"), ("topics", "buchstaben"), ("topics", "sankt-martin"), ("topics", "menschen"), ("topics", "haustiere"), ("topics", "blockwelt"), ("topics", "berufe"), ("topics", "ausschneiden"), ("topics", "tanzen"), ("topics", "autos"), ("topics", "drachen"), ("topics", "baufahrzeuge"), ("topics", "deutschland"), ("topics", "babys"), ("topics", "maerchen"), ("topics", "wetter"), ("topics", "einsatzfahrzeuge"), ("topics", "verkehrsmittel")),
        )
        self.assertEqual(set(self.manifest["categories"]), {"fahrzeuge"})
        self.assertEqual(set(self.manifest["topics"]), {"herbst", "bauernhof", "weihnachten", "dinosaurier", "weltraum", "blumen", "meerestiere", "sport", "einhoerner", "winter", "advent", "obst", "gemuese", "fasching", "fruehling", "ostern", "muttertag", "sommer", "halloween", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge", "deutschland", "babys", "maerchen", "wetter", "einsatzfahrzeuge", "verkehrsmittel"})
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
