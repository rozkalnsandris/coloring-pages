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
    "fahrzeuge.html": "43d87010ea8e1b930ada3353331761fe7576685c",
    "herbst.html": "737c1eb83defb61164cac0fba91177e4f8336201",
    "halloween.html": "7cb0e8e48d9f5460fdcd28a791282abbc96796d2",
    "weihnachten.html": "0f62e48b246751e73e839b39e1ee59539605e42f",
    "winter.html": "d323abea635cfa6b13a2a58debf06709e3bad44b",
    "advent.html": "5edd7abdde1a77e5eee472c8fd8319176e3820e2",
    "sommer.html": "ecc6f80c33fc4da105b484b6a1f0340d2df5f924",
    "fruehling.html": "e3e3f988fbe04e449e124329cafd912f06869d98",
    "ostern.html": "00fd8009a779bc7d757798320d3615c9acf61230",
    "blumen.html": "dde1cbe5a75cacd37c17e750df4476a599c49a63",
    "sport.html": "2165c104e125c49cd19792a74482b1ec7baa89c4",
    "einhoerner.html": "96a6a6c0996566fe1e9be1857a37d88362218c9e",
    "dinosaurier.html": "d65800f5620cc9b2ab7264399a34153a58b8243f",
    "bauernhof.html": "1b7031f93abcc3ef24611a72d2ac8447045433e7",
    "obst.html": "ac80e5ef3f737b4170d0962ca8302dcd78c6f3c7",
    "gemuese.html": "8da0375bdd64ab4cea2c4d77de10eda902ad1399",
    "meerestiere.html": "f940a77d9d52a94dc21a37ff796398bd34d2c97c",
    "weltraum.html": "630ed052ac18d64a34c8396ef54774afbf77b258",
    "zahlen-lernen.html": "f51f0767eb8decec63d6329e921c76d4d09908a9",
    "wildtiere.html": "03bd477af89da5fc74a982e818cd43e50ee9f4bb",
    "buchstaben.html": "9caa3efea8bfd55081d4089b075429eb6eb0a871",
    "sankt-martin.html": "d08eec5c6c7bce30f65514dd8193f4bbc3ba3d4d",
    "menschen.html": "156aacc9db97d6f77de1641e5da1c3c4a2b08fd9",
    "haustiere.html": "2935430cb8f54354585203394bb69eac460c82c2",
    "blockwelt.html": "aac90629d5402f972eb145162234262431bdbc2b",
    "berufe.html": "abd61ecfb88f7423ebffb51aa53d6fe39b055800",
    "ausschneiden.html": "3f6a2e5d57dbb2134941ab4cb3ac8386929eafa0",
    "tanzen.html": "52070e691d8d8efceb5daca419f753a13d190fe2",
    "autos.html": "c2eba491ce688b73613a07987936dd9fbc2b9e69",
    "drachen.html": "0e7d26b1f5edd7ff468203732157f7d8fa4c9163",
    "baufahrzeuge.html": "b1bf07e38e99ca0ec74e27792e09b17b4201487d",
    "deutschland.html": "7ae86e0cd639f3356186f43c788a6a1d21d3085c",
    "babys.html": "279db3870767e3d48454f7e0ca6667f6f0be1b8e",
    "maerchen.html": "533788b6cf3b5129713bfe36b8b95880677143ec",
    "wetter.html": "eb6acfd09754957b07333bc616418524dee06f7b",

    "einsatzfahrzeuge.html": "0580f4688549e307804987cdbddf70d60dcc5d2c",
    "verkehrsmittel.html": "4b6294123b67110b8db7ac997cecb4c5e3fc2ddf",
    "nikolaus.html": "77c1857672638461b731a0903c9962c73d1f4101",
    "kuchen-suesses.html": "624922a9ca68f32d80d9d4628138d9f3e5df0934",
    "lesen.html": "c6d56fe1f83986862f4120a071fee3bde6a8d6de",
    "schulanfang.html": "1b9da217cc3775af537bb11002544fb8dc47cf92",
    "fasching.html": "b5f55f90c50dc44c49ef5cac24224ca7ab35bb32",
    "muttertag.html": "ccc054b699ba1c6e4c29eb9039ad30d6ad0748b9",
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
        self.assertEqual(set(self.content["pages"]), {"fahrzeuge", "herbst", "halloween", "weihnachten", "winter", "advent", "sommer", "fruehling", "ostern", "blumen", "sport", "einhoerner", "dinosaurier", "bauernhof", "obst", "gemuese", "meerestiere", "weltraum", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge", "deutschland", "babys", "maerchen", "wetter", "einsatzfahrzeuge", "verkehrsmittel", "nikolaus", "kuchen-suesses", "lesen", "schulanfang", "fasching", "muttertag"})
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
        self.assertEqual(set(self.content["pages"]), {"fahrzeuge", "herbst", "halloween", "weihnachten", "winter", "advent", "sommer", "fruehling", "ostern", "blumen", "sport", "einhoerner", "dinosaurier", "bauernhof", "obst", "gemuese", "meerestiere", "weltraum", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge", "deutschland", "babys", "maerchen", "wetter", "einsatzfahrzeuge", "verkehrsmittel", "nikolaus", "kuchen-suesses", "lesen", "schulanfang", "fasching", "muttertag"})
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
