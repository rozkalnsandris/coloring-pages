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
    "fahrzeuge.html": "4a3513298ca62313df7070328aaf5583f4c768f5",
    "herbst.html": "f2e60621f6ac339ffc637874ea0004458ee2ee01",
    "halloween.html": "e921b324a7550aea304e64b96c739add5d59e2e2",
    "weihnachten.html": "883181cbfe1db203e44917999344efec141f725d",
    "winter.html": "33988f9024f898d42b9f515de396850cb89d59b2",
    "advent.html": "1c9d38c70dc86e2deab4a92cdb5dc4513d19a594",
    "sommer.html": "4cab4f6359e62834b7f8e5eb8bdcffcd60c99de8",
    "fruehling.html": "9211b25e83488a9ea9276c8d166047ea88168536",
    "ostern.html": "5988d7cf13a8018228c2a06e54cc2adb09ab08bd",
    "blumen.html": "cb1181f980ec5beb53f3f379e1db9281d735d212",
    "sport.html": "51743167cb6ad8d38d463c2ee798b6f48b5d05d7",
    "einhoerner.html": "615dadaf7b68280df46913bc30cbeca1f4d2eae6",
    "dinosaurier.html": "286df4014fcd88faff31d84d329805d1033d1c46",
    "bauernhof.html": "266d6d1166a3af27a6a9f653902bdfed1a1c293f",
    "obst.html": "7bf178c08898fa169e5a3cddc61c165e1754e39f",
    "gemuese.html": "d9bda54992ff637c9945dc556b3c0de8d44575c8",
    "meerestiere.html": "c723281fb0824d23d3497ae3c10723a061e4a177",
    "weltraum.html": "9cc1b8377e0b2916e7d20ecccb2b78801141d5b7",
    "zahlen-lernen.html": "14037233c86051e739d9fc91e9e978fa7114dc21",
    "wildtiere.html": "28cd08224e0f5a8121e0d0bfbdd201a67b859234",
    "buchstaben.html": "0b2006f055e63ca0eec39dae0d74a7db1ca7a8c2",
    "sankt-martin.html": "fb6572ebca3492f4c237c9140db83a6c8683a43e",
    "menschen.html": "c13a6e1dce97aa5f53d94876ba203d50e57987a2",
    "haustiere.html": "8e05c295d05d2b1f19acaf9d36c94a45afb02f03",
    "blockwelt.html": "0980293fcc15597018eeb0b31fb3a5d8ecd3cb6c",
    "berufe.html": "8fb0e61ba119b0642646fd3b35c124eeeb902124",
    "ausschneiden.html": "2a8a4e97d405f6a5f0c298ef78c11b43c43a7664",
    "tanzen.html": "9b09e238a2687fa7c1f1bce0d3341e0d5a000a30",
    "autos.html": "f8baef0d5bb5038820fbaa14661b1f34243dc23b",
    "drachen.html": "e75fd001a814723b97c7876f6d3141263fbde7d4",
    "baufahrzeuge.html": "8e9929465cf249370dcac65a84567c6f6d6d1d76",
    "deutschland.html": "5e7043f8ca2674f8fa14be136ec0e2cd424a498f",
    "babys.html": "b7a5312f0a43511fb0424deebf74d706e6feedef",
    "maerchen.html": "74868c4771660d3a4ade05e6ea59e88760f3cd1c",
    "wetter.html": "657ef78ca3dc73ababdc27b8e1e9bd7c11a0adf6",

    "einsatzfahrzeuge.html": "6375406ca98162753e887a44bce9dfc6062331a1",
    "verkehrsmittel.html": "0bde82a02dbdf9ad311a641f7d18c50e91928eca",
    "nikolaus.html": "8d6fa1109e95a7ff68fe2cc995ef52087827f988",
    "kuchen-suesses.html": "90010f02dea7d261692c71ba284b46c7db0d16c2",
    "lesen.html": "ae14210367919c9e47b103ba74d6faae742cb78c",
    "schulanfang.html": "c8872c45af969cf1d64c065b0350e724a1aa09e0",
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
