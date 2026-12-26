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
    "herbst.html": "6b58b1d7842d4ee4956a3cffc6951116265d7552",
    "halloween.html": "003d9136a784a5abffcd2c07c3747edcfaba7c45",
    "weihnachten.html": "70f0e84ce19aa7e5ecc2b020c11b75f7390580ea",
    "winter.html": "563feae3a3509d45fa9e26f8f7c774a6486887da",
    "advent.html": "ca27ceb8234e7bf0592803c60e948600265bcd0f",
    "sommer.html": "c277508edf4929dfba16530398a13a41b56a4e4d",
    "fruehling.html": "9055dbda2fd8d716cd9fd09613ce97b037f7777d",
    "ostern.html": "8ca64303c9afed492d0191924c0ba127c9ffdaa9",
    "blumen.html": "10bb45279561fe6ac7c8dc064e5ae8f988547d86",
    "sport.html": "f02ab0fb5632b0fe11e26f82d16ac80486c49e54",
    "einhoerner.html": "03a04f0317f6b5142c3131deb69541e6d1ed4123",
    "dinosaurier.html": "4cb4e9ec0d0f733dbff9581ff0d0ffff39c72325",
    "bauernhof.html": "d24441bab2f2a2cbbd6f71cca0278a1470379b40",
    "obst.html": "4fb784fce96fc933d0cb3674e5785becbd09944f",
    "gemuese.html": "9e0b1f0e29e9c6d839ccb89523fad15fe8b65480",
    "meerestiere.html": "132ebfb0df04a407d69ac0847f8b6afd76cb0f64",
    "weltraum.html": "4de7d5d16f631cf6e542cdaa0d0122eb28ec2c42",
    "zahlen-lernen.html": "4938913ec1ade30eeda77a68433a9e3ff3ccec1b",
    "wildtiere.html": "08731e294bc7e01abeeae2a5f864b5a348672d0f",
    "buchstaben.html": "e117199a5ae76c2cd359752ae8bd070c1044ee7d",
    "sankt-martin.html": "a6de9e0b93cfd7a05368edf91acc1949920be8ed",
    "menschen.html": "9056bb83c3899e312435d7b49190eef5b5a0c0c2",
    "haustiere.html": "9ead6102d87c1185d9c5eee1d24797e50ee0a551",
    "blockwelt.html": "2404c81079e513bd69050fd6e77f9ed5c20d46c9",
    "berufe.html": "0e5c1358feaecc9ab02078621f0b3b72d82929ef",
    "ausschneiden.html": "6ca5b457258ad3c25e04e543b45835d83c22fb36",
    "tanzen.html": "be307e0e130a1e68e46d8342b7de36f6627f8eb4",
    "autos.html": "6b9bea75397dbee4020f25e5c0b068ecd15dd2cd",
    "drachen.html": "58347adf66a3895345ef94c46729de9448390410",
    "baufahrzeuge.html": "24371b492d0760a1c3ec6112a977dc030dc2f98e",
    "deutschland.html": "4fbf7b5800d1bb6daac0ee9ba97115b130d81ec4",
    "babys.html": "b9cc6c13d024bee83de03d1aa14c9c36b43c27ee",
    "maerchen.html": "a83b57c2d4bb8b8d9ed47aa300ca290cb8bfb564",
    "wetter.html": "e3b5f8890f1f65e15f8dc6c4f4a87017862febbe",

    "einsatzfahrzeuge.html": "4194fb1b150ad4cf026b37713f94a2e0bcfbd05d",
    "verkehrsmittel.html": "6bece4faeaf50d18a29c4d32742f1972d047b7ea",
    "nikolaus.html": "3fdf0cea9772e1d7c90e93bbb2a72dbfe654f880",
    "kuchen-suesses.html": "6f3bbd95a3513184b43f2cbe565f7b1d26701fbb",
    "lesen.html": "3262462e4336294b77b411bdd30cdf86697f0707",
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
            (("categories", "fahrzeuge"), ("topics", "herbst"), ("topics", "halloween"), ("topics", "weihnachten"), ("topics", "winter"), ("topics", "advent"), ("topics", "sommer"), ("topics", "fruehling"), ("topics", "ostern"), ("topics", "blumen"), ("topics", "sport"), ("topics", "einhoerner"), ("topics", "dinosaurier"), ("topics", "bauernhof"), ("topics", "obst"), ("topics", "gemuese"), ("topics", "meerestiere"), ("topics", "weltraum"), ("topics", "zahlen-lernen"), ("topics", "wildtiere"), ("topics", "buchstaben"), ("topics", "sankt-martin"), ("topics", "menschen"), ("topics", "haustiere"), ("topics", "blockwelt"), ("topics", "berufe"), ("topics", "ausschneiden"), ("topics", "tanzen"), ("topics", "autos"), ("topics", "drachen"), ("topics", "baufahrzeuge"), ("topics", "deutschland"), ("topics", "babys"), ("topics", "maerchen"), ("topics", "wetter"), ("topics", "einsatzfahrzeuge"), ("topics", "verkehrsmittel"), ("topics", "nikolaus"), ("topics", "kuchen-suesses"), ("topics", "lesen")),
        )
        self.assertEqual(set(self.manifest["categories"]), {"fahrzeuge"})
        self.assertEqual(set(self.manifest["topics"]), {"herbst", "bauernhof", "weihnachten", "dinosaurier", "weltraum", "blumen", "meerestiere", "sport", "einhoerner", "winter", "advent", "obst", "gemuese", "fasching", "fruehling", "ostern", "muttertag", "sommer", "halloween", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge", "deutschland", "babys", "maerchen", "wetter", "einsatzfahrzeuge", "verkehrsmittel", "nikolaus", "kuchen-suesses", "lesen"})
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
