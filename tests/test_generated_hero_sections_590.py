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
    "herbst.html": "2e093dc88e50612832c2fa5cdc498c542764969c",
    "halloween.html": "dde2198d48463c3672c73c7cda96d8b4c7e38613",
    "weihnachten.html": "32d5b3f718e072c688c6ad97f8392aea68a0710d",
    "winter.html": "f50e9d8ba344d58f0c616be4d8da8ff0225c5389",
    "advent.html": "28296b8a748464906eab45aad608abedfe6e17f3",
    "sommer.html": "6a9c062708df599c990aa5bdce039f2cad35884e",
    "fruehling.html": "ceb3c7362bf7ec3cba5cfdd582d24b82935ec888",
    "ostern.html": "b4f7e64d6a460cf0d57681b6156df325334d6f0f",
    "blumen.html": "0d9665aa9e87a12cdb4be718089f34ee22874faa",
    "sport.html": "d0bfc0601171978da5422647d6f6600dd2e1dd05",
    "einhoerner.html": "1b568a5a3e8c4b2e4980f11398bce2cb7e6875e6",
    "dinosaurier.html": "df526e894df7a61a7e27b547c97bfafe433bab61",
    "bauernhof.html": "d809ac62615580c8f31f15960eda8e91838a2955",
    "obst.html": "333660ce5d537fd6e9e1b950239db92864db88de",
    "gemuese.html": "d3b344fdfde4e4a19b22989cbff7b6632f7784a1",
    "meerestiere.html": "527c6b82c7cd25ed75b92124298210f16449c2ff",
    "weltraum.html": "571c5d84330d654ad963a3644070f9cfd496d3a0",
    "zahlen-lernen.html": "6ee90a3517aae3268f23e4c868cd97cfec207570",
    "wildtiere.html": "0e7e841e6903c37b3ea81af0fc24ce410697e773",
    "buchstaben.html": "1aee9564bf6a722ac7332322bed53302414ff568",
    "sankt-martin.html": "47d6a5dd163032e9b9ca12ae681488894eafa23e",
    "menschen.html": "960218b601fa201149b13ac14d757de48e5fd2d5",
    "haustiere.html": "d60d07fc06ec0a822fb2f7457ea459cbc54a8c42",
    "blockwelt.html": "c8a9f8a6f6a13945b8813ce8b982040d327d51f0",
    "berufe.html": "2f0d56a9ad66fd4f60eabf692b715e33a566137d",
    "ausschneiden.html": "541c2ae50746ec2b501d7ee6fa1ec7cd179344b4",
    "tanzen.html": "9333651e5d4e824b0f11c88b850ff2370885b383",
    "autos.html": "a0ec22d17694bda7525d1e05e5c03e8f56a13071",
    "drachen.html": "217ab3050e933a5eeaa94435d84726cf8adb2394",
    "baufahrzeuge.html": "d8af531ed2e39edd9221682cc55fb997e4cb72ad",
    "deutschland.html": "746064f685bb6efdceffb7f7a9eb1802ff5d1334",
    "babys.html": "39bf92040f3cdb2bc2d3c17c4ffd5f06708b187b",
    "maerchen.html": "a5235b584186fffd812e2d8caf8b724d1567061d",
    "wetter.html": "88d81306cdac4fdff84364e873515a19db8540fe",

    "einsatzfahrzeuge.html": "41cc56fa5ba35dbd12a5831d44f2a3be0ca4acc0",
    "verkehrsmittel.html": "4ecebabf2f9b63ad967398f3b16efb988fe6a413",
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
        self.assertEqual(set(self.content["pages"]), {"fahrzeuge", "herbst", "halloween", "weihnachten", "winter", "advent", "sommer", "fruehling", "ostern", "blumen", "sport", "einhoerner", "dinosaurier", "bauernhof", "obst", "gemuese", "meerestiere", "weltraum", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge", "deutschland", "babys", "maerchen", "wetter", "einsatzfahrzeuge", "verkehrsmittel"})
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
        self.assertEqual(set(self.content["pages"]), {"fahrzeuge", "herbst", "halloween", "weihnachten", "winter", "advent", "sommer", "fruehling", "ostern", "blumen", "sport", "einhoerner", "dinosaurier", "bauernhof", "obst", "gemuese", "meerestiere", "weltraum", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge", "deutschland", "babys", "maerchen", "wetter", "einsatzfahrzeuge", "verkehrsmittel"})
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
