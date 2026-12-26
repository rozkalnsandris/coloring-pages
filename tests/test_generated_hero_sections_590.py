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
    "herbst.html": "0b7b8ec8b1444d6077ed3250fcf93b563fed2ee1",
    "halloween.html": "850501f1519c99f965b180a0b932d40675d461f4",
    "weihnachten.html": "e1fde8fb2f5f677c3df657e031c01073a1c6372e",
    "winter.html": "4491f4932c6439f16856c622b5a8d8d340344d9b",
    "advent.html": "b26791a6a69d741ce9ff809509cce5bea5e370fc",
    "sommer.html": "0be89bfdf16a3cbc99f84630872b23abe0615a8e",
    "fruehling.html": "3c12b9c55fb1515a7ca85732e8f34537a28b0df5",
    "ostern.html": "95bd20c361e7ca1e3956f9c9fe8ae122dc1c9210",
    "blumen.html": "d6d36e86bb0d3aaf1f0e53c80b11777a5505ffc7",
    "sport.html": "06a80b4dd84096457a6e117079148f8c8d40bb67",
    "einhoerner.html": "b3a59d0bffedd21323d21d631e04c3006621faf6",
    "dinosaurier.html": "fc43b19e58a24d0526bfc7ff4496dacb0b461f30",
    "bauernhof.html": "73767a336aaa11350188ae596067e44a95053ba4",
    "obst.html": "ef21a7e10557e117b94febdcc9948424e277a0f9",
    "gemuese.html": "db7dac8319de4f98afb64a9c8b88d744f142da9d",
    "meerestiere.html": "76ba7c83d7452e7519b75925c40da6996dad4766",
    "weltraum.html": "3fb868254b75c20f170cc83456c12e7b5c9b401f",
    "zahlen-lernen.html": "2aa666b643324e92f5a7e759b049674f66a26dfe",
    "wildtiere.html": "1652704925e3ed3416b2fb68273e2cb6117da444",
    "buchstaben.html": "91320bb620f650e06a09edfbdead758e33a909d3",
    "sankt-martin.html": "78eae9cc06cc819d4880940d64f522e9bb741475",
    "menschen.html": "4bbcef6866db468c2a0f2d7523d84ad4cfd7e5bd",
    "haustiere.html": "f4d13950b81e09821ffc25bcf93e2971c8adf162",
    "blockwelt.html": "dd1b1d84897056f5337b46312107f94c2d3d70e0",
    "berufe.html": "3516d780b44e9ca87b2705a7bedd8eec1c3575b7",
    "ausschneiden.html": "a98d86864870d578ecc9fda55dc9a1994583118c",
    "tanzen.html": "b9cf01abae949cbde3e6b406c51df8c72804bda1",
    "autos.html": "2438f11fd5e9ab9e950573c4b2d67a99fb8bd133",
    "drachen.html": "b4ffc0a812d80af58ae94e22c3734b02784f740a",
    "baufahrzeuge.html": "9f9502a0ec4c6f04db4de29ac6ecb21da751ebf0",
    "deutschland.html": "3c340ea6401f856b925a72db3149c65a8ef77b58",
    "babys.html": "68de226669df635b1083f4ca46b8fb2063c64515",
    "maerchen.html": "6e4f1a7df0ec4b86e0dbce81a91823ac533b8d49",
    "wetter.html": "c3804a33afcebdef18ba2489d3b1569936d961b6",

    "einsatzfahrzeuge.html": "3269cd3f0ccab196294592732997662f28a79503",
    "verkehrsmittel.html": "a9c2011b231bcbe1ba06e187dc90599e0e90803f",
    "nikolaus.html": "7cd6c242d25434c36ae47bbaba8227bdf576a2a5",
    "kuchen-suesses.html": "adebfc784f13338444a74a9ed797ff5a5d972267",
    "lesen.html": "a9af6dc95449588c8a922209e2349287f3bed941",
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
        self.assertEqual(set(self.content["pages"]), {"fahrzeuge", "herbst", "halloween", "weihnachten", "winter", "advent", "sommer", "fruehling", "ostern", "blumen", "sport", "einhoerner", "dinosaurier", "bauernhof", "obst", "gemuese", "meerestiere", "weltraum", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge", "deutschland", "babys", "maerchen", "wetter", "einsatzfahrzeuge", "verkehrsmittel", "nikolaus", "kuchen-suesses", "lesen"})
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
        self.assertEqual(set(self.content["pages"]), {"fahrzeuge", "herbst", "halloween", "weihnachten", "winter", "advent", "sommer", "fruehling", "ostern", "blumen", "sport", "einhoerner", "dinosaurier", "bauernhof", "obst", "gemuese", "meerestiere", "weltraum", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge", "deutschland", "babys", "maerchen", "wetter", "einsatzfahrzeuge", "verkehrsmittel", "nikolaus", "kuchen-suesses", "lesen"})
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
