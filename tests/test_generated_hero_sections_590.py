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
    "herbst.html": "9373b13e54d0b84144e49cecd67117b75d08b829",
    "halloween.html": "6fc4fc5bfca92c9ea2cfdd2f44d4936b35210263",
    "weihnachten.html": "9f1f4a3e5e735833b5b292be5c8aadc916b3a4a1",
    "winter.html": "945459c9a9366a64cb8bd36ebd0b72e26b752d36",
    "advent.html": "54d2bdbd842d13b7cdb9c1a896e4e7776d09a5a4",
    "sommer.html": "4b6293b2dd33124d260effed33ef08a21edd4272",
    "fruehling.html": "31b66cf8e9c1be0457be54a2ff2775ce58b77e5d",
    "ostern.html": "193f001f45702374ff41fa7741ecf741e4858338",
    "blumen.html": "2bd4aad250570546b408397a6fbdee3abbf12143",
    "sport.html": "99c29c90f8cb1f2e0c2411f7e676b72eab415f0a",
    "einhoerner.html": "c23470f48fcc07b224ff7f665c9659f1a9b4bc77",
    "dinosaurier.html": "68e8a40fbe2a76205648ad0029c180a16918c8a5",
    "bauernhof.html": "d51fe4879df84793c85218c3218b491b225addf8",
    "obst.html": "37df3015a72afda7a02b747e12fe7014e96df952",
    "gemuese.html": "e7f2415190ac40a7253bbe428281bf3100d80156",
    "meerestiere.html": "6c23127bdfd3dd7c352311f97fdf26e62ef41fe7",
    "weltraum.html": "c471d316bc12d549daae154ee773a94a70c3a1e9",
    "zahlen-lernen.html": "efd8c5c7570915866baf0c3bdff2f38629bee2b1",
    "wildtiere.html": "9b9d52bbb33b41ecb31de0eadbf28f74dba0e91d",
    "buchstaben.html": "653a055832dbd7469143b2e5a3c1184c3b8f38ba",
    "sankt-martin.html": "13968fdcdca2b757163b1dae9fc475f8696e96d7",
    "menschen.html": "91954a1f48f3e36ffca80b82942ecc51eb6b75d9",
    "haustiere.html": "87a61dfd1a89c62e2b5c032f28cda12bb48ff9e4",
    "blockwelt.html": "6fa45b623ffe91e658abc2b2374ce4643ba40ebf",
    "berufe.html": "9ac01dda6f19875eff42519fdb0de44d822fcd4b",
    "ausschneiden.html": "a80eb919daf3880f5365093ba6233c5ace549358",
    "tanzen.html": "f2298e7ef1580f0a0287b1a21a43efa08573657e",
    "autos.html": "0da913dc65aa2bba080aed3c4ea993561c82b529",
    "drachen.html": "f026a923c91d29e93a81db5645b3487f134c129c",
    "baufahrzeuge.html": "da9bd0a48350c3cf6d03c63d844a364311aea693",
    "deutschland.html": "94a155a63d0f8a87b907e5362f0685a661695ad6",
    "babys.html": "70d403659369be4e9b6de7e87b5bf990a7d442c2",
    "maerchen.html": "58c0fa727812ec0b1761c329339d422d5c2e5136",
    "wetter.html": "19d7d86a0cb4fdf6dcb87a2f750e579aafc65105",

    "einsatzfahrzeuge.html": "e2a89f7b20dc8acfabb4ad0b5b9ae60e174e96a5",
    "verkehrsmittel.html": "12cbb61a18f06471eb94db4f1bac50ec7a03fa23",
    "nikolaus.html": "927b5f1fa2fde1199e56d4eb7da68cb4e33000e2",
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
        self.assertEqual(set(self.content["pages"]), {"fahrzeuge", "herbst", "halloween", "weihnachten", "winter", "advent", "sommer", "fruehling", "ostern", "blumen", "sport", "einhoerner", "dinosaurier", "bauernhof", "obst", "gemuese", "meerestiere", "weltraum", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge", "deutschland", "babys", "maerchen", "wetter", "einsatzfahrzeuge", "verkehrsmittel", "nikolaus"})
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
        self.assertEqual(set(self.content["pages"]), {"fahrzeuge", "herbst", "halloween", "weihnachten", "winter", "advent", "sommer", "fruehling", "ostern", "blumen", "sport", "einhoerner", "dinosaurier", "bauernhof", "obst", "gemuese", "meerestiere", "weltraum", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge", "deutschland", "babys", "maerchen", "wetter", "einsatzfahrzeuge", "verkehrsmittel", "nikolaus"})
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
