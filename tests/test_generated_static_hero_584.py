"""#584: strict source-generated static Hero art, preserving indexed initial HTML."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from render_landing_hero_static import (  # noqa: E402
    TARGETS, build_pages, image_fragment, marker, render_page,
    ManifestValidationError,
)

# Git blob SHA-1 of each reviewed, pre-marker source HTML at main before #584.
ORIGINAL_BLOBS = {
    "fahrzeuge.html": "3af9a70f5d919ea91c2eab88728ab324c5890aa1",
    "herbst.html": "ef8c70c20930903b47647ded2ddd517f9effbe61",
    "halloween.html": "f9c98ec8964fafdc4fa4ac9a92f4b2e1f9997b8d",
    "weihnachten.html": "e8ba7c0094a2a39828f370b707c5cd6163500734",
    "winter.html": "b8327d4946345d70fae0018b0c821f41b4a6b34c",
    "advent.html": "5f894f82cf62a9c2886f7acc0745e08f5bdd5a33",
    "sommer.html": "9c3054347f92619b69ddd967b56ead2cd0d83cb5",
    "fruehling.html": "a73c6a071923deebbaeea41a68643f2e19a73cc6",
    "ostern.html": "9fac96223ee1ad7998c24f702d287eb35035d194",
    "blumen.html": "f706e03f171ce8a8be9c2624f3ee4500be1d0bf7",
    "sport.html": "3cf008d8358fb26b329e2a6b1af61ca6ce1d3951",
    "einhoerner.html": "2557277f91d0523cb2d8c0e3305a3ffcef9652e2",
    "dinosaurier.html": "699e647baf95b6c6f0b0c520434c56a36ad013ef",
    "bauernhof.html": "14b4a30a4389053a0ee6d03f49614ef19058af05",
    "obst.html": "d4faa0d097318b5cf8cd5166093e88b138937441",
    "gemuese.html": "a3f6f0da59e8e2dfdc2d2ddbe45909927e2269ac",
    "meerestiere.html": "39f594fcfb53c7da3ee222b1dcbfe0dee0a95536",
    "weltraum.html": "3c7a851864c000ae5bf1bab9502eac23817eb493",
    "zahlen-lernen.html": "35c8b6f622c058e87853ee2eeeb020be279c37b8",
    "wildtiere.html": "3ad6bb78525cde879f3801872a468e8bb2ab617a",
    "buchstaben.html": "c6e7e70a99d0432d6654f24e00719944ba683e75",
    "sankt-martin.html": "a607a0adff964f4c30afb2d1d2fac6a985994d45",
    "menschen.html": "5443a2f1f3bc3b13093af0c832fcc2a46cc49922",
    "haustiere.html": "ca717a0a439a98190d20103832dabfc2cd54f167",
    "blockwelt.html": "29aeaa266ab7676dcdd87acdcef11e63f6caa043",
    "berufe.html": "0a9a406982d63afc510a4ae0d64202e3510937e9",
    "ausschneiden.html": "7fa07a464f62ef266b8ca9cbdac43c41389efcb2",
    "tanzen.html": "a8d71a1ebbc416eb8a376e963130531944eacd31",
    "autos.html": "ebdcc076b38bd1452cf43dc3b8236a87bcf11538",
    "drachen.html": "bb636ebacf706684e4dbc83d6ab2231d5da09eb1",
    "baufahrzeuge.html": "2e0ea951ad96655268dd16d599870f3eaaee6164",
    "deutschland.html": "230b667f14670ccbc980a9e60b93ffeede448ce6",
    "babys.html": "91e0db502e9e526df1e674718e9edd52318a07dd",
    "maerchen.html": "2fec6af92ef90f3daea51a710ac49f095e6b403d",
    "wetter.html": "aaac20da1dbce64f523f1b0afa9b6974458351c1",

    "einsatzfahrzeuge.html": "157f3f1e1670be75ee50d357e5c2c99fcf7abf1c",
    "verkehrsmittel.html": "c17422c8c6ceea77306f9f237052ba76b2ccf50c",
    "nikolaus.html": "b26e1421e30430feee91f1c11f55a29e2e8bdba6",
    "kuchen-suesses.html": "087de978cc4de2877d95856e1b7260e903fb812e",
    "lesen.html": "07aab5e99a8882e681a51ea1b2137cf1987cb882",
    "schulanfang.html": "1272d4d3050093752c9bc1a7e17b49a794e8bd1f",
}


class GeneratedStaticHero584Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(
            (ROOT / "metadata/landing-hero.v1.json").read_text(encoding="utf-8")
        )

    def test_generated_html_matches_exact_validated_art(self):
        pages = build_pages(ROOT)
        self.assertEqual(set(pages), set(ORIGINAL_BLOBS))
        for namespace, slug, filename, wrapper in TARGETS:
            with self.subTest(filename=filename):
                page = (ROOT / filename).read_text(encoding="utf-8")
                record = self.manifest[namespace][slug]
                self.assertEqual(pages[filename], page)
                self.assertIn(image_fragment(record), page)
                self.assertEqual(page.count(marker(namespace, slug, "start")), 1)
                self.assertEqual(page.count(marker(namespace, slug, "end")), 1)
                self.assertIn(wrapper, page)

    def test_cli_check_is_read_only(self):
        targets = [ROOT / filename for _, _, filename, _ in TARGETS]
        before = [hashlib.sha256(path.read_bytes()).hexdigest() for path in targets]
        result = subprocess.run(
            [sys.executable, "tools/render_landing_hero_static.py", "--check"],
            cwd=ROOT, capture_output=True, text=True, timeout=20, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("matches reviewed manifest", result.stdout)
        after = [hashlib.sha256(path.read_bytes()).hexdigest() for path in targets]
        self.assertEqual(before, after)

    def test_missing_duplicate_moved_and_stale_fragments_fail(self):
        for namespace, slug, filename, wrapper in TARGETS:
            page = (ROOT / filename).read_text(encoding="utf-8")
            record = self.manifest[namespace][slug]
            start = marker(namespace, slug, "start")
            end = marker(namespace, slug, "end")
            for altered in (
                page.replace(start, "", 1),
                page.replace(end, "", 1),
                page.replace(start, start + start, 1),
                page.replace(start, "", 1).replace(wrapper, wrapper + start, 1)
                    .replace(end, end + start, 1),
                page.replace(wrapper, wrapper + wrapper, 1),
            ):
                with self.subTest(filename=filename), self.assertRaises(
                    ManifestValidationError
                ):
                    render_page(altered, namespace, slug, record, wrapper)
            stale = page.replace('fetchpriority="high"', 'fetchpriority="low"', 1)
            self.assertNotEqual(
                render_page(stale, namespace, slug, record, wrapper), stale
            )

    def test_stripping_only_markers_restores_original_html_bytes(self):
        for namespace, slug, filename, _ in TARGETS:
            page = (ROOT / filename).read_text(encoding="utf-8")
            self.assertEqual(page.count("<!-- landing-hero:"), 2)
            stripped = page.replace(marker(namespace, slug, "start"), "", 1)
            stripped = stripped.replace(marker(namespace, slug, "end"), "", 1)
            data = stripped.encode("utf-8")
            git_blob = b"blob " + str(len(data)).encode("ascii") + b"\x00" + data
            self.assertEqual(
                hashlib.sha1(git_blob).hexdigest(), ORIGINAL_BLOBS[filename]
            )
            self.assertEqual(page.count('<h1 id="category-title">'), 1)
            self.assertIn(f'canonical" href="https://ausmalwiese.de/{slug}"', page)
        self.assertEqual(
            (ROOT / "herbst.html").read_text(encoding="utf-8").count(
                '<article class="coloring-card">'
            ), 6
        )

    def test_no_new_routes_topics_or_binary_assets(self):
        self.assertEqual(
            tuple((ns, slug) for ns, slug, _, _ in TARGETS),
            (("categories", "fahrzeuge"), ("topics", "herbst"), ("topics", "halloween"), ("topics", "weihnachten"), ("topics", "winter"), ("topics", "advent"), ("topics", "sommer"), ("topics", "fruehling"), ("topics", "ostern"), ("topics", "blumen"), ("topics", "sport"), ("topics", "einhoerner"), ("topics", "dinosaurier"), ("topics", "bauernhof"), ("topics", "obst"), ("topics", "gemuese"), ("topics", "meerestiere"), ("topics", "weltraum"), ("topics", "zahlen-lernen"), ("topics", "wildtiere"), ("topics", "buchstaben"), ("topics", "sankt-martin"), ("topics", "menschen"), ("topics", "haustiere"), ("topics", "blockwelt"), ("topics", "berufe"), ("topics", "ausschneiden"), ("topics", "tanzen"), ("topics", "autos"), ("topics", "drachen"), ("topics", "baufahrzeuge"), ("topics", "deutschland"), ("topics", "babys"), ("topics", "maerchen"), ("topics", "wetter"), ("topics", "einsatzfahrzeuge"), ("topics", "verkehrsmittel"), ("topics", "nikolaus"), ("topics", "kuchen-suesses"), ("topics", "lesen"), ("topics", "schulanfang")),
        )
        self.assertEqual(set(self.manifest["categories"]), {"fahrzeuge"})
        self.assertEqual(set(self.manifest["topics"]), {"herbst", "bauernhof", "weihnachten", "dinosaurier", "weltraum", "blumen", "meerestiere", "sport", "einhoerner", "winter", "advent", "obst", "gemuese", "fasching", "fruehling", "ostern", "muttertag", "sommer", "halloween", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge", "deutschland", "babys", "maerchen", "wetter", "einsatzfahrzeuge", "verkehrsmittel", "nikolaus", "kuchen-suesses", "lesen", "schulanfang"})
        self.assertTrue((ROOT / "bauernhof.html").exists())
        self.assertTrue((ROOT / "weihnachten.html").exists())
        self.assertTrue((ROOT / "dinosaurier.html").exists())
        self.assertTrue((ROOT / "weltraum.html").exists())
        self.assertTrue((ROOT / "blumen.html").exists())
        self.assertTrue((ROOT / "meerestiere.html").exists())
        self.assertTrue((ROOT / "sport.html").exists())
        self.assertTrue((ROOT / "einhoerner.html").exists())
        self.assertTrue((ROOT / "winter.html").exists())
        self.assertTrue((ROOT / "advent.html").exists())
        self.assertTrue((ROOT / "obst.html").exists())
        self.assertTrue((ROOT / "gemuese.html").exists())
        self.assertFalse((ROOT / "fasching.html").exists())
        self.assertTrue((ROOT / "fruehling.html").exists())
        self.assertTrue((ROOT / "ostern.html").exists())
        self.assertFalse((ROOT / "muttertag.html").exists())
        self.assertTrue((ROOT / "sommer.html").exists())
        self.assertTrue((ROOT / "halloween.html").exists())
        self.assertTrue((ROOT / "zahlen-lernen.html").exists())
        self.assertTrue((ROOT / "tanzen.html").exists())
        self.assertTrue((ROOT / "autos.html").exists())
        self.assertTrue((ROOT / "drachen.html").exists())
        self.assertTrue((ROOT / "baufahrzeuge.html").exists())
        self.assertTrue((ROOT / "deutschland.html").exists())


if __name__ == "__main__":
    unittest.main()
