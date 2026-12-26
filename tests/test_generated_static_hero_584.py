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
    "herbst.html": "baf41bc2687db4ccc538d78fcf044767d4c15066",
    "halloween.html": "a176157424454807616db7453f4a9171303f20ff",
    "weihnachten.html": "8e833128ac49aa1b8a1e38333326618c416f9e05",
    "winter.html": "3b0f5ee75ba64b2f6385b0976e770a5e8deda733",
    "advent.html": "f7670ba3b964118a61d9c89044ed11f16890ca2b",
    "sommer.html": "38b5410a56167059b6586d610718405b79e22097",
    "fruehling.html": "bcc0a660a86c69eee11bcbc41d01486346b4d588",
    "ostern.html": "d3cfac9202ad9957ef89dd1c68041eecbfe8b146",
    "blumen.html": "35a4e5c1d810fb94918a2471fb900a26379b03ec",
    "sport.html": "19888c5e664d4cee22a0e614c763c523e06bbadd",
    "einhoerner.html": "a904be3fd149ee3b2e33bed3c97a9897e19698b8",
    "dinosaurier.html": "4028c0cddf51e05a3a164db322d948ba7ce6b5c7",
    "bauernhof.html": "6620b940eb7870d237e774d5e4b27b686b5b6cf5",
    "obst.html": "bec9f505520778ca4467ae62d9397a69c6345983",
    "gemuese.html": "f328d31898c963655102df244486cfcaa6f480b5",
    "meerestiere.html": "f0012f913b8e72c7d0e47f755534d22cc339be6c",
    "weltraum.html": "47e32a05bf0db799bdae7bf9e530fe5e7b4c326b",
    "zahlen-lernen.html": "c5c762370d7164cbb7ec9eb700299f0d851b8c2a",
    "wildtiere.html": "c146b6c9a9fb8e4c924a95947ba67664d0265ab2",
    "buchstaben.html": "3fb1036f76e050d55fc2410ad18adefc67eccb60",
    "sankt-martin.html": "3ec8dc64979513b1330efdf4fd84d77bbc8d88ff",
    "menschen.html": "6a70e18b2534f4068267ea3224f227695ad2d03b",
    "haustiere.html": "6544c95529ba78592895b40079d2f7a01b0c4b73",
    "blockwelt.html": "85aa5c6406bc7c3aa287b25cd4cca537ba4ff652",
    "berufe.html": "57cb2bc0e6fa51fde7971eda235695ed8cb13afb",
    "ausschneiden.html": "ba912f023b2387d703fe9d8c9a5e11853b3c6391",
    "tanzen.html": "0208f8e96ae90e7c54a4a57158a4daf8df40299c",
    "autos.html": "d79334a11b8f10949174833bc803aee29c92c045",
    "drachen.html": "ef22d37cc8c636fce6bf8b74a4d6c13dcb9da2af",
    "baufahrzeuge.html": "4d1978c13b2104601cab390c243c891becf272a2",
    "deutschland.html": "829cf0097178c9d4506309e5fd6e28694991604d",
    "babys.html": "9e52e93aa9d45ba1d3f7f0ace137cfa3656ca816",
    "maerchen.html": "47244014127324173d5a4cc0e9ad6c9ac0e26a65",
    "wetter.html": "7339da41e483e14c67681bf076f4fe2c6497b10d",

    "einsatzfahrzeuge.html": "a673963d74b7d943105aa83c19224e09ecb71812",
    "verkehrsmittel.html": "30325bf5b0e41b752224ace2c570b4c0032aa34e",
    "nikolaus.html": "5fe9ad1e4c5ac83211939fad32b1cf1137d7c84e",
    "kuchen-suesses.html": "06ef6bf5c23e37df4f998a85eb59f74c8872da8f",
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
            (("categories", "fahrzeuge"), ("topics", "herbst"), ("topics", "halloween"), ("topics", "weihnachten"), ("topics", "winter"), ("topics", "advent"), ("topics", "sommer"), ("topics", "fruehling"), ("topics", "ostern"), ("topics", "blumen"), ("topics", "sport"), ("topics", "einhoerner"), ("topics", "dinosaurier"), ("topics", "bauernhof"), ("topics", "obst"), ("topics", "gemuese"), ("topics", "meerestiere"), ("topics", "weltraum"), ("topics", "zahlen-lernen"), ("topics", "wildtiere"), ("topics", "buchstaben"), ("topics", "sankt-martin"), ("topics", "menschen"), ("topics", "haustiere"), ("topics", "blockwelt"), ("topics", "berufe"), ("topics", "ausschneiden"), ("topics", "tanzen"), ("topics", "autos"), ("topics", "drachen"), ("topics", "baufahrzeuge"), ("topics", "deutschland"), ("topics", "babys"), ("topics", "maerchen"), ("topics", "wetter"), ("topics", "einsatzfahrzeuge"), ("topics", "verkehrsmittel"), ("topics", "nikolaus"), ("topics", "kuchen-suesses")),
        )
        self.assertEqual(set(self.manifest["categories"]), {"fahrzeuge"})
        self.assertEqual(set(self.manifest["topics"]), {"herbst", "bauernhof", "weihnachten", "dinosaurier", "weltraum", "blumen", "meerestiere", "sport", "einhoerner", "winter", "advent", "obst", "gemuese", "fasching", "fruehling", "ostern", "muttertag", "sommer", "halloween", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge", "deutschland", "babys", "maerchen", "wetter", "einsatzfahrzeuge", "verkehrsmittel", "nikolaus", "kuchen-suesses"})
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
