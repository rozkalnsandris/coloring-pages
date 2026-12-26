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
    "herbst.html": "54811667196d661b064c87a0f8f30b752a639e3b",
    "halloween.html": "33914f2b2cd44dfe289c3073ca981f872226a470",
    "weihnachten.html": "8d0a23caa784aa75b8f2cfbbad74d97f70a61c76",
    "winter.html": "5fc9d618eab6d607c19540a17f93f4e6394ebf2c",
    "advent.html": "27b9760bd81e3f4c38078683dbc53330cf95ffa8",
    "sommer.html": "523338229f2973b5351a97514a04df1306e32c17",
    "fruehling.html": "bd68dcb680056aafe868979b5ff8f8b3e849bcdc",
    "ostern.html": "39618054ff9f7388492f3468307a3889df5e73df",
    "blumen.html": "4f217af3c1eb7cb15dfdc32b82a2e7f9ef3fb8ef",
    "sport.html": "28fadb11944a962c357fad211804c8625b1fb228",
    "einhoerner.html": "c3ab6e12635c57b708e8cea96892f035e20087be",
    "dinosaurier.html": "f7df2d2bd5d9308ecfa7ff89dea45ebec8ee21bf",
    "bauernhof.html": "c5bd78ad198fa0e9361e23024f0011f869c781ee",
    "obst.html": "414fb9c4520ca581c4b5b15c6d76543b02ca67cb",
    "gemuese.html": "e042957a83e8a9dfcab29a3f46c5260713cf506a",
    "meerestiere.html": "88214f71e48ced694592ee52319e0404cd590e59",
    "weltraum.html": "63579c172a06136986f84c79e52ce8b160ae1467",
    "zahlen-lernen.html": "19ffdbbbfb6efc88b4c85eacd841f8489c586bd1",
    "wildtiere.html": "c6a9f76854734a82e7aeaa19803400b00c650753",
    "buchstaben.html": "d928e65348a8f057e09796b31c702e3e11c1f45a",
    "sankt-martin.html": "829817a62908a4a6bdcbe8ebdcb8b2e58b30cd19",
    "menschen.html": "f0ea4aca2f0e6310552160addcbf9a7eeed5aaf7",
    "haustiere.html": "5455538d61a81f4658f9f7825d93ebe411620c18",
    "blockwelt.html": "7b37be11de87f0129e9fbc701dfecb327d6e6d2d",
    "berufe.html": "9bdc58ecca5657978bd1d87e7b51dbcb31ebe42b",
    "ausschneiden.html": "5c26123cf5824a9ca16d4fd7331365d070b543ac",
    "tanzen.html": "37223f82c598193a8e8f8a4bcc294307be501a61",
    "autos.html": "738e8ff9dee56b06c3f3a1babe8db30e8f0377e7",
    "drachen.html": "b979d26fa05751d7ff9033dbc32843fe2043b620",
    "baufahrzeuge.html": "92b43eeaa85d491d81722b965336cc8d365f30b2",
    "deutschland.html": "4d6454f3e842d2e997b9cc931c023bd96367f1b6",
    "babys.html": "091e1aca395ed5bab3c8c12c51ea03f2309779d5",
    "maerchen.html": "6be0683630384d08a46289054bd911e98974a44c",
    "wetter.html": "c495efcaeae0d50fd62796dded0b807a11b76ed6",

    "einsatzfahrzeuge.html": "4f4f6acc92c3dbe983f293eca029e636b27c0220",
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
        self.assertEqual(set(self.content["pages"]), {"fahrzeuge", "herbst", "halloween", "weihnachten", "winter", "advent", "sommer", "fruehling", "ostern", "blumen", "sport", "einhoerner", "dinosaurier", "bauernhof", "obst", "gemuese", "meerestiere", "weltraum", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge", "deutschland", "babys", "maerchen", "wetter", "einsatzfahrzeuge"})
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
        self.assertEqual(set(self.content["pages"]), {"fahrzeuge", "herbst", "halloween", "weihnachten", "winter", "advent", "sommer", "fruehling", "ostern", "blumen", "sport", "einhoerner", "dinosaurier", "bauernhof", "obst", "gemuese", "meerestiere", "weltraum", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge", "deutschland", "babys", "maerchen", "wetter", "einsatzfahrzeuge"})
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
