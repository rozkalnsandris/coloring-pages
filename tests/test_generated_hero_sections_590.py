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
    "herbst.html": "d2d0d6f2ec68e568d58cb08f1e381cc25038e7c2",
    "halloween.html": "462130baec809d2b07899c42912f9b81feabfb52",
    "weihnachten.html": "baf489616b1f21957f9ce097d78b01713bc8b1fd",
    "winter.html": "8e8c8bf4acebb2da27910aeace26b337b5599370",
    "advent.html": "5168f7ba70fcc7d384374b7b6748751f02cf9536",
    "sommer.html": "ca570e3fba3501e16fa92f082a7819c18962326a",
    "fruehling.html": "948ebdbdb027002f242c21ba33e376c82cc9e6b2",
    "ostern.html": "b77411691776bd54a04c003cb8f063be2a755013",
    "blumen.html": "52d4ab532f6da2be1323f6a665ef9b695e76815b",
    "sport.html": "ae9034328792825e15e58637392373e15170ac0c",
    "einhoerner.html": "909349501e121aa3d74a1017391a6ad782c02048",
    "dinosaurier.html": "41e049e1be0a9c0e926ee33e921443af7413ab97",
    "bauernhof.html": "8ff0b63d459b53c167eb4e5305545dd7e195dae7",
    "obst.html": "7738c38de0a8dbd93d19b5d81e308bb16e0e7547",
    "gemuese.html": "338d0f71e0f82a440cdc83f1c5d7b9c851fb6cc9",
    "meerestiere.html": "c97f03f0664d3848386b965f0a8a65532239b928",
    "weltraum.html": "3186a9a582d84df05a0d86330dc80686063ef2b5",
    "zahlen-lernen.html": "9dea8d315e8e9b57cef4dc7ef0a1fda25d91020f",
    "wildtiere.html": "0144fa1f41cfaf21e36177aa5894079a89967679",
    "buchstaben.html": "2edc4e815a89424375ec3257745d3531ca16b76d",
    "sankt-martin.html": "0705f2d1567a713888359d05c8cc71d47b57e21b",
    "menschen.html": "f865f17b45d7fe2db301ff738028710ca65287fe",
    "haustiere.html": "10ae52b899dec2a451c74ade24829aa6c56ab187",
    "blockwelt.html": "0a6b5ab974ea3c6106634ed97aa8cfd986f0d095",
    "berufe.html": "5bc152ce34fe74a46ccf0c2808727f313bbc4ebb",
    "ausschneiden.html": "85e1710c780e8db5f3828bd9884a9f19814fea07",
    "tanzen.html": "d24efaed91537ffec6a720255689b5fd56c18cc0",
    "autos.html": "8bc602ce43fcb8f0091da042127a693a3e4b4547",
    "drachen.html": "6d0dd38caa59894fb5424a950155d10783d5fcdb",
    "baufahrzeuge.html": "4fd61be23f1167c1e011d4f25de745a516489a2c",
    "deutschland.html": "1b534f91dc9741420e6b6a8fd81c16c30bf4c41c",
    "babys.html": "0ff126616d42a7c08482bfa1a15b2986832872c4",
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
        self.assertEqual(set(self.content["pages"]), {"fahrzeuge", "herbst", "halloween", "weihnachten", "winter", "advent", "sommer", "fruehling", "ostern", "blumen", "sport", "einhoerner", "dinosaurier", "bauernhof", "obst", "gemuese", "meerestiere", "weltraum", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge", "deutschland", "babys"})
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
        self.assertEqual(set(self.content["pages"]), {"fahrzeuge", "herbst", "halloween", "weihnachten", "winter", "advent", "sommer", "fruehling", "ostern", "blumen", "sport", "einhoerner", "dinosaurier", "bauernhof", "obst", "gemuese", "meerestiere", "weltraum", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge", "deutschland", "babys"})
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
