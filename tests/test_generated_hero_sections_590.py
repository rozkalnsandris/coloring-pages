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
    "fahrzeuge.html": "f2954975f9f2b7130293b9e6d6a6b278760c3c0e",
    "herbst.html": "7ac45f77892842f1fc171092b505967eb4f42218",
    "halloween.html": "6d28429921a8f7a79fe4439c9a97f19f273f705b",
    "weihnachten.html": "32f883c010a6eddbbb7db433d16bd6bd576f873d",
    "winter.html": "278c43f4074e033fd1d767dc42966b917a31e127",
    "advent.html": "e44af881ee4b48dea3cb847de0a7df3b26b02af8",
    "sommer.html": "28ec673d6b291db5dd830cbfcc162cf097789c6b",
    "fruehling.html": "878081df45e951283ebb68b011a62321ca8f80d9",
    "ostern.html": "c4790dd620d34d2954b31e2e451aa2f2720a8eea",
    "blumen.html": "46a9d32ec9dc3fc110c0268f63ea1b45d7fdfe19",
    "sport.html": "d7c5cacf16ec7ce79a923fae31f568f8e1b94f9d",
    "einhoerner.html": "08fdc53742e4fdb08b69e6cd87a670059e5dda9c",
    "dinosaurier.html": "0df17a52d3b44e4c34ce6fc2f7b9d0ef80dc9fbf",
    "bauernhof.html": "8bbb70c28a2d1e8e264e8c65fb2acd8b32684b44",
    "obst.html": "1e38e92b916c8e1ea6c2b505043a6dbb3da2f4c2",
    "gemuese.html": "bf06ba0736a832cbc5fe9f3ca9ed3871fbb4265c",
    "meerestiere.html": "f7a75f86a903447c8e384f22b2c8917f0f474964",
    "weltraum.html": "20f93b3d3c723e85b61a41fdf1e379409fec8c61",
    "zahlen-lernen.html": "01ef956082ad21136fd6c6b7ae978a48ce0d4ebc",
    "wildtiere.html": "364500bf14c445f15b7aeb25ef6dd7b60ad99f78",
    "buchstaben.html": "dc10b23565f946db0e43fc9ce3493c83259ddc6c",
    "sankt-martin.html": "53765cc7dcf01c8e0f9e4affb21ef9e8934af847",
    "menschen.html": "d2ae719fc69bc8eff34dbabfc96d1a1b3f071f90",
    "haustiere.html": "f10ef7610817c7c9868996598308b81ef8f8ae1f",
    "blockwelt.html": "7961e9872def18f8d7aeed7db934a776d98f4a62",
    "berufe.html": "cd0ee83a8cb0f2a4538beff70092c16fd590de3e",
    "ausschneiden.html": "b1e54294ccc0411a61ab1033c3cc44562e96a0ed",
    "tanzen.html": "bd15160b45817e60379615d9c57f7181c810f319",
    "autos.html": "1225bc268798aba399bb1015122df33d4a61b8e6",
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
        self.assertEqual(set(self.content["pages"]), {"fahrzeuge", "herbst", "halloween", "weihnachten", "winter", "advent", "sommer", "fruehling", "ostern", "blumen", "sport", "einhoerner", "dinosaurier", "bauernhof", "obst", "gemuese", "meerestiere", "weltraum", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos"})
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
        self.assertEqual(set(self.content["pages"]), {"fahrzeuge", "herbst", "halloween", "weihnachten", "winter", "advent", "sommer", "fruehling", "ostern", "blumen", "sport", "einhoerner", "dinosaurier", "bauernhof", "obst", "gemuese", "meerestiere", "weltraum", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos"})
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
