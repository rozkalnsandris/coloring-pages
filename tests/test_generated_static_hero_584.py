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
    "fahrzeuge.html": "4bb9206e595d27c61ca53b25feef8f2e06b22920",
    "herbst.html": "99f043e09804bc4d10219aac29f3a15647f65b3f",
    "halloween.html": "da935ed3e97b94114397904b0cecebb6c40f00f7",
    "weihnachten.html": "e9bed410a9d2537f073f768c69677a941a5234e3",
    "winter.html": "e069280e095757095f07898d0772a40f7b8ba8b1",
    "advent.html": "4e92bc49eb857a7bddad906edcf011de5749fbe0",
    "sommer.html": "33b061e18dad15639679b2b5650917e656b7fd67",
    "fruehling.html": "0b4ebcd4c416d33849355a7adfaeeefdca0d7c65",
    "ostern.html": "15fa499e1c7ca29581ffe378218e5713ae45218d",
    "blumen.html": "5de29972015792398f9aa1d5b142037a21226153",
    "sport.html": "26c283d72ba2086ee806200acc15ce0ea130255f",
    "einhoerner.html": "f7e91ed61e9110bb91ae3eb5307fac33e6e4bd94",
    "dinosaurier.html": "7253709dc4ec4431eb6488091398906a987cf647",
    "bauernhof.html": "827348d66396e89858acd88b5f61dd6c87d76062",
    "obst.html": "c190a7c8d0e86472378a2ee7654166ce2d2d0174",
    "gemuese.html": "63545f1435eab0e999c18f54e5216190ce6975f6",
    "meerestiere.html": "a7f66525553f8994c9d50ee06cc83a023a01a043",
    "weltraum.html": "8dd904614596a741d18673fa504f0bfc7876bce3",
    "zahlen-lernen.html": "4dd6d1d920773c6d6752927c6361d40c74ada154",
    "wildtiere.html": "6c91b3be2bc0cc0e2a5de569211522d1eac75dbc",
    "buchstaben.html": "74048ded01d33e57ec77da577a4f257ae4cbe476",
    "sankt-martin.html": "e7acc435e19344e00d7a55fbb2f1aea7d35c4c0a",
    "menschen.html": "1512cdbb7cd1e691c7e97b3cf6b2360d5853ac3a",
    "haustiere.html": "12519ec9ddf1695de9b4c1ae9ea200e2a0bab176",
    "blockwelt.html": "b46dd3a933ef77e645b93b96acebbb6c9305364c",
    "berufe.html": "55099095f70fff254611c6777e7e83280db4ec8f",
    "ausschneiden.html": "c812f6b8c31b1692438adf76e5f24aa52a5d6158",
    "tanzen.html": "11651fd7226baa93da0401c40641757ad532cfec",
    "autos.html": "8d396b43de59ecb8824aeaf1c0caaa970883f870",
    "drachen.html": "a5a40a576d0dc009f58cce6e9823d5d1b581cafc",
    "baufahrzeuge.html": "b7bbe3f46a45dfa02b13d26e848ce0a790059216",
    "deutschland.html": "1ee5ef5283ad58ad4ca966354fb57a7167cb81c7",
    "babys.html": "b13d8cc1e0645933c5b1bb1e5c9b8fb9c2666342",
    "maerchen.html": "b67f235ce8301436fc91c91fcbb1adae8381e251",
    "wetter.html": "383f421cd35acd70c82c20e46ea3ae43176c6d12",

    "einsatzfahrzeuge.html": "4d31833fdb13540954ac99251412d72d3fdfad69",
    "verkehrsmittel.html": "d30fc54f485376556432a55d9fd29560851371dd",
    "nikolaus.html": "37b74457dd4a21a8653a110e5878af8428ca9740",
    "kuchen-suesses.html": "e159b2a2c99886c873b33347204aa6f7bc6b4b09",
    "lesen.html": "8081fbb097e2663179a7bf0c2440b9ed8192eec1",
    "schulanfang.html": "5a849fe0a5c15ce12f3af47d4580852ab20ce9b3",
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
            (("categories", "fahrzeuge"), ("topics", "herbst"), ("topics", "halloween"), ("topics", "weihnachten"), ("topics", "winter"), ("topics", "advent"), ("topics", "sommer"), ("topics", "fruehling"), ("topics", "ostern"), ("topics", "blumen"), ("topics", "sport"), ("topics", "einhoerner"), ("topics", "dinosaurier"), ("topics", "bauernhof"), ("topics", "obst"), ("topics", "gemuese"), ("topics", "meerestiere"), ("topics", "weltraum"), ("topics", "zahlen-lernen"), ("topics", "wildtiere"), ("topics", "buchstaben"), ("topics", "sankt-martin"), ("topics", "menschen"), ("topics", "haustiere"), ("topics", "blockwelt"), ("topics", "berufe"), ("topics", "ausschneiden"), ("topics", "tanzen"), ("topics", "autos"), ("topics", "drachen"), ("topics", "baufahrzeuge"), ("topics", "deutschland"), ("topics", "babys"), ("topics", "maerchen"), ("topics", "wetter"), ("topics", "einsatzfahrzeuge"), ("topics", "verkehrsmittel"), ("topics", "nikolaus"), ("topics", "kuchen-suesses"), ("topics", "lesen"), ("topics", "schulanfang")),
        )
        self.assertEqual(set(self.manifest["categories"]), {"fahrzeuge"})
        self.assertEqual(set(self.manifest["topics"]), {"herbst", "bauernhof", "weihnachten", "dinosaurier", "weltraum", "blumen", "meerestiere", "sport", "einhoerner", "winter", "advent", "obst", "gemuese", "fasching", "fruehling", "ostern", "muttertag", "sommer", "halloween", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge", "deutschland", "babys", "maerchen", "wetter", "einsatzfahrzeuge", "verkehrsmittel", "nikolaus", "kuchen-suesses", "lesen", "schulanfang"})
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
