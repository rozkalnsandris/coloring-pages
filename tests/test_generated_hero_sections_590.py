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
    "herbst.html": "8ca3357694854bca6035dbaa5ab1f8ba01d7606b",
    "halloween.html": "99c41bf141479f24e611ee075d647946a266ead3",
    "weihnachten.html": "2becbede0c4d7f7156ea95458ab98592c5c0b946",
    "winter.html": "bf2592207f83b35309e8efccde17742070cf0119",
    "advent.html": "bc2b5c1878675442360309c9fa8df0048fd86dd7",
    "sommer.html": "9ea3a9c686b0f70b313697a41e9dad5f01772b30",
    "fruehling.html": "89da7b6edf8fcda831f254aaf94a117f0b69c0ba",
    "ostern.html": "c15af65b8d36fe65e1a86f6a0b23bbe0c54f1672",
    "blumen.html": "5f45bdc1cffd80f965707a8872ce871bc89e9f4b",
    "sport.html": "68530bf4aa99c3bf768b680665c453ace63000cc",
    "einhoerner.html": "5a89f2ff3b781580341eac7baf379653c7392f9e",
    "dinosaurier.html": "316916e96ecf2ca351be285bcfbf5f26801c3838",
    "bauernhof.html": "3048f852fe5e6718f933d24a13b6c6b78e07bced",
    "obst.html": "3b8b281051f9cee00c92e30c5c490cb2ac59469e",
    "gemuese.html": "ca0a083e2093464b7f7c1cb917b55a66f422ebf9",
    "meerestiere.html": "295dbb8d3d4d4d8b6a141f415d603402e03708bd",
    "weltraum.html": "f56b5d2da5ea1e4b3d8f3f2693feca5a11c1b4d7",
    "zahlen-lernen.html": "36ff5038ce0be13e077ec902fc5136abf6f558d0",
    "wildtiere.html": "be8b543c4676bc57e09789462f67d974c73ef2e9",
    "buchstaben.html": "dedf9965a22ca5f98b75a1e033d9a6e8b2cbf788",
    "sankt-martin.html": "b8475265974b846e7965ad1550e3e97c19aac1bf",
    "menschen.html": "056ec637ccf131b89f62c956dcd43b82da83a8c3",
    "haustiere.html": "3cae572edc004eac7edfc585e9bfb747a33ed20c",
    "blockwelt.html": "f22bfba380ceae71b42871335b157717b51585f8",
    "berufe.html": "6b805d025153a6995d5acc264a06f04f913c1b83",
    "ausschneiden.html": "741be86467ab7b6ad1b5ba9e3189768d467f92f6",
    "tanzen.html": "e4ca2a50c6026651091016531dba538e8e68c62b",
    "autos.html": "76516932bbfcfbd029554d8dd861982188387ff7",
    "drachen.html": "a42a4447bc3ec25a4f3e3f138999ce28ae3fa543",
    "baufahrzeuge.html": "342c2bd34ae4e25e83015a7f7402031b1abb06c6",
    "deutschland.html": "8326e5c0f1bbab32573299554dc1455839a62a0b",
    "babys.html": "3ccd1415aa5de4aa23549a999c0f3f3ef8dcd0bc",
    "maerchen.html": "f8cebee9ceee932ca2eea55559af922bde72c003",
    "wetter.html": "66c66b60f96647f40f1180a6c94ce95b132ee8c7",

    "einsatzfahrzeuge.html": "969203736c951e8e8e0df761810078dc2a808feb",
    "verkehrsmittel.html": "99d095ec4351bd08a31762db52d72e5667d96339",
    "nikolaus.html": "c3428a7ff21f76f945e734e4fab239fed55f021e",
    "kuchen-suesses.html": "0ec2ca9e149b7aa352846e067234b56d7ef4e145",
    "lesen.html": "7fa57bffc782794f4e0c6f75828cd410664e83a4",
    "schulanfang.html": "32ccb9e38614a13fff406d6af7e14ec5ced576c7",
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
        self.assertEqual(set(self.content["pages"]), {"fahrzeuge", "herbst", "halloween", "weihnachten", "winter", "advent", "sommer", "fruehling", "ostern", "blumen", "sport", "einhoerner", "dinosaurier", "bauernhof", "obst", "gemuese", "meerestiere", "weltraum", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge", "deutschland", "babys", "maerchen", "wetter", "einsatzfahrzeuge", "verkehrsmittel", "nikolaus", "kuchen-suesses", "lesen", "schulanfang"})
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
        self.assertEqual(set(self.content["pages"]), {"fahrzeuge", "herbst", "halloween", "weihnachten", "winter", "advent", "sommer", "fruehling", "ostern", "blumen", "sport", "einhoerner", "dinosaurier", "bauernhof", "obst", "gemuese", "meerestiere", "weltraum", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge", "deutschland", "babys", "maerchen", "wetter", "einsatzfahrzeuge", "verkehrsmittel", "nikolaus", "kuchen-suesses", "lesen", "schulanfang"})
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
