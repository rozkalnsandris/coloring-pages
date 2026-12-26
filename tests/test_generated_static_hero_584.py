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
    "herbst.html": "9bdb349debadfec73d5742c64b01753f4e177851",
    "halloween.html": "dbc2bfcd36f003d672af13936f287015a9b0f541",
    "weihnachten.html": "52d676437adee20541d958f413feed53f857d6f1",
    "winter.html": "597346a9b8c29e2c9afaf8bc2d55c64f05e525fb",
    "advent.html": "c9a8877b610391f2d385b8506eb3cc9f57f135e0",
    "sommer.html": "3fdb4e58424f54dc2a7e5835e7225e0dad588d6f",
    "fruehling.html": "18be7d1a577ef9d97f096ec0c7ce81fc89296d31",
    "ostern.html": "2ede400ed4d056f1d84790ec4aab6fa52a277001",
    "blumen.html": "75e28af8d6c83aa72e6f70b8033d2cc54bcb62c4",
    "sport.html": "dfad43c0f55e7c36f87957d0720b6b8331fdcf43",
    "einhoerner.html": "b601f8462a7ebc91fe83ee02e799d73e70608adb",
    "dinosaurier.html": "887e73483de1a1d713d73129d97d1211016581b4",
    "bauernhof.html": "a9b698183761a84cf80bdafdb20773250eb61daf",
    "obst.html": "3f17f4218388fe5f60d2381ac03fd7956f99886c",
    "gemuese.html": "8957b5a9f58bc0ab3c5c705b8cd613f8a1cbb125",
    "meerestiere.html": "c1022e5af63acbbc9591fce7774729eba0d5824a",
    "weltraum.html": "cbfe95a36f470b906ca608d76a5a2b58bd2eaff0",
    "zahlen-lernen.html": "b0649ab2a738cc9b01d8512fa4a17d516bfa1602",
    "wildtiere.html": "93622b9b8ecb93515c8e3751731e25c366aa6631",
    "buchstaben.html": "0381037131da7b17f12e214ebf12936eae08fcfb",
    "sankt-martin.html": "f4bc5da1b75978db4f7991ce75290a640638468e",
    "menschen.html": "0b185cf2eefefc52e865fc06b88da47f80cdba04",
    "haustiere.html": "c5850af14746bafa0a4f1fd270f7451a01eb23c7",
    "blockwelt.html": "6641362395dea1f5d6ef9f2be28d0eb995723af6",
    "berufe.html": "b2fde41feee2a4ea27cc3fbf0af357b12bcb9f79",
    "ausschneiden.html": "a16b0908da19f87f0f502adba490df0f4504e319",
    "tanzen.html": "e428e7039f23ad99b96ac2f9122a538d7362a61d",
    "autos.html": "2726a194becb1293e9c55967d8da2612dcac11e8",
    "drachen.html": "aa9dfe3a30ce2ef070c911e547a4da063dc6a797",
    "baufahrzeuge.html": "c8691de22fffaceb0d4e7c0e408b845d7fa27ff0",
    "deutschland.html": "db78ec0f4e8c3938c1c83d1100f78c3743b497f8",
    "babys.html": "013ee6f25125cd71377a76b5fe9cbd2b8befb529",
    "maerchen.html": "22660b3573853d9d1a0f93366be1fc2a56d5fda2",
    "wetter.html": "a5e48a85405cee72f66102ebff2767df1e445023",

    "einsatzfahrzeuge.html": "1fa1eb59b89822e92d383f029934c25a624dad2d",
    "verkehrsmittel.html": "80e0e8288c47214c8f304c6c3d6f87f1c4ff958e",
    "nikolaus.html": "a6f2f2ad8f6f611cc7ba34180965417541717c51",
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
            (("categories", "fahrzeuge"), ("topics", "herbst"), ("topics", "halloween"), ("topics", "weihnachten"), ("topics", "winter"), ("topics", "advent"), ("topics", "sommer"), ("topics", "fruehling"), ("topics", "ostern"), ("topics", "blumen"), ("topics", "sport"), ("topics", "einhoerner"), ("topics", "dinosaurier"), ("topics", "bauernhof"), ("topics", "obst"), ("topics", "gemuese"), ("topics", "meerestiere"), ("topics", "weltraum"), ("topics", "zahlen-lernen"), ("topics", "wildtiere"), ("topics", "buchstaben"), ("topics", "sankt-martin"), ("topics", "menschen"), ("topics", "haustiere"), ("topics", "blockwelt"), ("topics", "berufe"), ("topics", "ausschneiden"), ("topics", "tanzen"), ("topics", "autos"), ("topics", "drachen"), ("topics", "baufahrzeuge"), ("topics", "deutschland"), ("topics", "babys"), ("topics", "maerchen"), ("topics", "wetter"), ("topics", "einsatzfahrzeuge"), ("topics", "verkehrsmittel"), ("topics", "nikolaus")),
        )
        self.assertEqual(set(self.manifest["categories"]), {"fahrzeuge"})
        self.assertEqual(set(self.manifest["topics"]), {"herbst", "bauernhof", "weihnachten", "dinosaurier", "weltraum", "blumen", "meerestiere", "sport", "einhoerner", "winter", "advent", "obst", "gemuese", "fasching", "fruehling", "ostern", "muttertag", "sommer", "halloween", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge", "deutschland", "babys", "maerchen", "wetter", "einsatzfahrzeuge", "verkehrsmittel", "nikolaus"})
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
