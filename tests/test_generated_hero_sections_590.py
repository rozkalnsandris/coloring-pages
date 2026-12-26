"""#590: deterministic full-section source Hero template, three approved pages."""
from __future__ import annotations

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from render_landing_hero_sections import (  # noqa: E402
    ManifestValidationError, ROUTES, SCHEMA, build_pages,
    render_section, replace_section, validate_sections_data,
)
from validate_landing_hero_manifest import parse_manifest  # noqa: E402

SOURCE = ROOT / "metadata/landing-hero-sections.v1.json"
APPROVED = ROOT / "metadata/landing-hero.v1.json"
BASELINE_BLOBS = {
    "fahrzeuge.html": "cb311185480c95e0a5822037e79dc88fb47185e2",
    "herbst.html": "d703ba5d90a8ab81586648a5e0a4ee51c868b566",
    "halloween.html": "c1c892c215c3eca00814c3bc1e4369788ee2fd5d",
    "weihnachten.html": "3f0a7a6a7abefd61a0cf3e08c1f814f78d060f94",
    "winter.html": "38424bce197725cc7867720d2b258d1c03ae19c0",
    "advent.html": "48b89fba2af3db813323524d348ea943ffec406e",
    "sommer.html": "c12c515315492f062a4f3562e405f9fc66b8bb38",
    "fruehling.html": "532d2852f5dd47e68358163a118cc20636ad9113",
    "ostern.html": "48db11646e4050ecc485f307e168d91cf86de9a3",
    "blumen.html": "71d18df27c5f38dccf34338107e84351df8de8ac",
    "sport.html": "c52c6c6df4f713a4347d21fdcef900a861f88a54",
    "einhoerner.html": "73441dfa0b997a517468d7286fe9814924095acd",
    "dinosaurier.html": "cb0fb229319b8fd8f0b1c50ef21b1c677a4aa5e4",
    "bauernhof.html": "ca34d837278efc2c546dc743a7d61a4a8aff8ce7",
    "obst.html": "5f47dd731d91451cc85ba94983dd6a8076145ba7",
    "gemuese.html": "a7589cbd822cad1e8239aac55c3f4ab393345f50",
    "meerestiere.html": "5f8b427523aed9ec5d85ed58d09dd81100864b96",
    "weltraum.html": "3211b9c83d2b14f468a86e389c0d07b6d10bb31b",
    "zahlen-lernen.html": "e7d96bf1b29f34d945dcc12dfcfeb5194fb87df8",
    "wildtiere.html": "79d56773b7fa04df047958c9daa0fd187901491f",
    "buchstaben.html": "abe169d7d0bc4a95035413466326951e92e999cc",
    "sankt-martin.html": "51d0f0e3e089102357fb7187505cc28184ab0a94",
    "menschen.html": "72416114a22cf5619e9cfd6a6979722d471b95d5",
    "haustiere.html": "eb4a5c1b40969ae78e8c9a68a37f6d4a35a98d74",
    "blockwelt.html": "d44e8539c772b264e5f3dd2d70446faa87ba4278",
    "berufe.html": "34628520d892d5d0466710d4af4ce63f0012ae8b",
    "ausschneiden.html": "c461757a6bd0e48759d627c293add7323069ddc2",
    "tanzen.html": "167caa9a493e991b023c3b83f8bf12f27fdfa7e9",
    "autos.html": "bb2544b0d13c22921c200e050b328e81c38c1bbc",
    "drachen.html": "0564278ae9ad7f16404e0c0ac2c8ef7db62e1a38",
    "baufahrzeuge.html": "16a7954c7191df726246d5e03c4fd4a20d69def7",
    "deutschland.html": "c1e395dd05fb88fa1374320ba960f9f542886b09",
    "babys.html": "4ae4f8851973ad3dbfe44549cffbe92075b2dbc4",
    "maerchen.html": "4154a3ca91690f3f311d284b4d300551f7bb892b",
    "wetter.html": "8007ecc34a10742071d94abd4ee721593668051c",

    "einsatzfahrzeuge.html": "887c4c4074b72382d2ec5d166349a31e7582de99",
    "verkehrsmittel.html": "6e3aa34d1ceedacb8bd18a7fda2f4431df979ada",
    "nikolaus.html": "5b805ba84fcc5a3f67681cbe7ee31c22a5a49979",
    "kuchen-suesses.html": "bbf8ae9585f3ab00c1e1927ed24c93fbd2e7db21",
}


def git_blob_sha(markup: str) -> str:
    data = markup.encode("utf-8")
    header = b"blob " + str(len(data)).encode("ascii") + b"\x00"
    return hashlib.sha1(header + data).hexdigest()


class StaticHeroSections590Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.content = parse_manifest(SOURCE.read_text(encoding="utf-8"))
        cls.art = json.loads(APPROVED.read_text(encoding="utf-8"))

    def test_full_initial_html_is_byte_identical(self):
        output = build_pages(ROOT)
        self.assertEqual(set(output), set(BASELINE_BLOBS))
        for slug, variant in ROUTES.items():
            with self.subTest(slug=slug):
                name = slug + ".html"
                original = (ROOT / name).read_text(encoding="utf-8")
                self.assertEqual(output[name], original)
                self.assertEqual(git_blob_sha(original), BASELINE_BLOBS[name])
                self.assertEqual(original.count('<h1 id="category-title">'), 1)
                self.assertIn(
                    '<link rel="canonical" href="https://ausmalwiese.de/'
                    + slug + '">', original,
                )
        self.assertEqual(
            output["herbst.html"].count('<article class="coloring-card">'), 6
        )
        self.assertEqual(
            output["halloween.html"].count('<article class="coloring-card">'), 6
        )

    def test_cli_check_is_read_only_and_passes(self):
        paths = [ROOT / name for name in BASELINE_BLOBS]
        before = [hashlib.sha256(path.read_bytes()).hexdigest() for path in paths]
        check = subprocess.run(
            [sys.executable, "tools/render_landing_hero_sections.py", "--check"],
            cwd=ROOT, capture_output=True, text=True, timeout=20, check=False,
        )
        self.assertEqual(check.returncode, 0, check.stderr)
        self.assertIn("match reviewed source", check.stdout)
        self.assertEqual(
            before, [hashlib.sha256(path.read_bytes()).hexdigest() for path in paths]
        )

    def test_approved_art_is_single_authority_not_duplicate_metadata(self):
        self.assertEqual(self.content["schema"], SCHEMA)
        self.assertEqual(set(self.content["pages"]), {"fahrzeuge", "herbst", "halloween", "weihnachten", "winter", "advent", "sommer", "fruehling", "ostern", "blumen", "sport", "einhoerner", "dinosaurier", "bauernhof", "obst", "gemuese", "meerestiere", "weltraum", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge", "deutschland", "babys", "maerchen", "wetter", "einsatzfahrzeuge", "verkehrsmittel", "nikolaus", "kuchen-suesses"})
        for slug, variant in ROUTES.items():
            section = render_section(
                slug, self.content["pages"][slug],
                self.art[variant["namespace"]][slug],
            )
            self.assertEqual(section.count("<img "), 1)
            self.assertIn(
                self.art[variant["namespace"]][slug]["image"], section
            )
            self.assertNotIn("canonical", section)
            self.assertEqual(section.count('<h1 id="category-title">'), 1)

    def test_invalid_or_unreviewed_metadata_fails_closed(self):
        self.assertIs(validate_sections_data(self.content), self.content)
        bad = []
        for mutation in (
            lambda d: d.update({"unreviewed": {}}),
            lambda d: d["pages"].update({"tanzen": {}}),
            lambda d: d["pages"]["fahrzeuge"].update({"namespace": "topics"}),
            lambda d: d["pages"]["herbst"].update({"heading": "<script>"}),
            lambda d: d["pages"]["herbst"].update({"intro": "x" * 421}),
            lambda d: d["pages"]["herbst"].update({"breadcrumbs": []}),
            lambda d: d["pages"]["herbst"]["breadcrumbs"][1].update(
                {"href": "javascript:alert(1)"}
            ),
            lambda d: d["pages"]["fahrzeuge"]["breadcrumbs"][-1].update(
                {"href": "/tanzen"}
            ),
            lambda d: d["pages"]["fahrzeuge"].update({"unexpected": True}),
            lambda d: d["pages"]["herbst"]["breadcrumbs"][0].update(
                {"label": "Elsewhere"}
            ),
        ):
            changed = deepcopy(self.content)
            mutation(changed)
            bad.append(changed)
        for changed in bad:
            with self.subTest(changed=changed), self.assertRaises(
                ManifestValidationError
            ):
                validate_sections_data(changed)
        raw = SOURCE.read_text(encoding="utf-8")
        duplicated = raw.replace('"schema":', '"schema": "bad", "schema":', 1)
        with self.assertRaises(ManifestValidationError):
            parse_manifest(duplicated)

    def test_stale_section_is_replaced_without_touching_other_html(self):
        for slug, variant in ROUTES.items():
            name = slug + ".html"
            original = (ROOT / name).read_text(encoding="utf-8")
            generated = render_section(
                slug, self.content["pages"][slug],
                self.art[variant["namespace"]][slug],
            )
            stale = original.replace(
                '<h1 id="category-title">',
                '<h1 id="category-title">Outdated ',
                1,
            )
            self.assertNotEqual(original, stale)
            self.assertEqual(replace_section(stale, slug, generated), original)
            for malformed in (
                original.replace('    <section class="category-hero', "", 1),
                original.replace('    <section class="category-hero',
                                 '    <section class="category-hero'
                                 '    <section class="category-hero', 1),
                original.replace('<h1 id="category-title">',
                                 '<h1 id="category-title"><h1 id="category-title">', 1),
            ):
                with self.assertRaises(ManifestValidationError):
                    replace_section(malformed, slug, generated)

    def test_no_new_routes_or_unreviewed_editorial_copy(self):
        self.assertEqual(set(self.content["pages"]), {"fahrzeuge", "herbst", "halloween", "weihnachten", "winter", "advent", "sommer", "fruehling", "ostern", "blumen", "sport", "einhoerner", "dinosaurier", "bauernhof", "obst", "gemuese", "meerestiere", "weltraum", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge", "deutschland", "babys", "maerchen", "wetter", "einsatzfahrzeuge", "verkehrsmittel", "nikolaus", "kuchen-suesses"})
        self.assertIn("tanzen", self.content["pages"])
        self.assertIn("bauernhof", self.content["pages"])
        self.assertEqual(
            self.content["pages"]["herbst"]["breadcrumbs"][1],
            {"href": "/jahreszeiten", "label": "Jahreszeiten & Feste"},
        )
        self.assertEqual(
            self.content["pages"]["fahrzeuge"]["heading"],
            "Kostenlose Fahrzeug-Ausmalbilder",
        )


if __name__ == "__main__":
    unittest.main()
