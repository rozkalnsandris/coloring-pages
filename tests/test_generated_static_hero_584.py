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
    "fahrzeuge.html": "7c01e6e86ad3c0a9d99b450c1ce9aa1b5a5e81e3",
    "herbst.html": "5d700e8de6bf1321a82adc9c359d270fb0f673c7",
    "halloween.html": "cf6e712f5cb52ad2bc0fa1ec9e373edbe0096c25",
    "weihnachten.html": "06f949ca1a003316c002c581bc2049878eca5de7",
    "winter.html": "a70d3b2570dd316c32622257dff4f249600d8d34",
    "advent.html": "3be4c9dedeebc895a4b61a04d253ce10aacfea2b",
    "sommer.html": "837abf04066418a4b394248b9e1860d9b6b6c8ec",
    "fruehling.html": "570b2e1929967e421ffa4cff3958e50943a1bea1",
    "ostern.html": "1d588883c31547220fa6d9910a14f24582b4f261",
    "blumen.html": "e9098da921fb68ccaf877933060fd4aef0880b1f",
    "sport.html": "4a0b1be466b196f9b0d08f59dc443868a43c6a02",
    "einhoerner.html": "b6075a9cd753ff84fb55264fabffb06a5af415da",
    "dinosaurier.html": "adee8d77cab691eeb142eb638ee37e31d1b965e8",
    "bauernhof.html": "d960d0ffd1b80d6d1620bf54e551f63b09622b31",
    "obst.html": "a6148f8a4610d8d9c702b67fc6e406309e07c1ca",
    "gemuese.html": "c62bf5e9b5bbc244d53e090e1b8425e46b8090e3",
    "meerestiere.html": "e84fd093718061985ff5c4dbaae50d51b6e38a1f",
    "weltraum.html": "35d5d9951e491c822d64de5b2bc067c9c1c389d9",
    "zahlen-lernen.html": "9fe2466d94b24548b77c40746183e4e0459b1450",
    "wildtiere.html": "9403c93415fc5d753e5deca0f3b58f405499053d",
    "buchstaben.html": "8bb989063fb5794884016b1b1f8b20889cacced2",
    "sankt-martin.html": "b5416aea454652717e0cfa73dbe837f02a50d7c2",
    "menschen.html": "b63b502a9e963f3bbbaa1de46abc86069bb45b84",
    "haustiere.html": "d46d88cabb336637b8c9638f2ce1e364d95594d1",
    "blockwelt.html": "cb773668542e8f9564aa16eda631b67a2e54064f",
    "berufe.html": "a42fbfae3b2baf6eb9148dd4de4344feab504bf0",
    "ausschneiden.html": "091df355086f09c7d51e1e68533876d4623a9df0",
    "tanzen.html": "e255a73ddbd2a599ebaa036be5238a4baa9dd22a",
    "autos.html": "463cb5c39da1002e6d76ab9fa51f1ef47e0b20ad",
    "drachen.html": "341b9a4cfcdc7a9772d71d39738c7784313d7037",
    "baufahrzeuge.html": "976a4bf31949cd813592d9c60dcd7365ff630ab0",
    "deutschland.html": "befe077c2bd0081e32f4b9d89d6f36d0cef3125f",
    "babys.html": "fa2375ba2cf70b3f25e740ad0976120269db5f57",
    "maerchen.html": "71287c273fa6bd30fe3b7197fed2e45f31a56c95",
    "wetter.html": "3cf1b4a37d991d41125446974eb83917b1e59ff9",

    "einsatzfahrzeuge.html": "d7775865e26b3ce0ef02955cb39f6d296d0113f6",
    "verkehrsmittel.html": "4119106beb9f09ed7a2284758c011401361e02a3",
    "nikolaus.html": "aa059604197e4d297655052da8b65d61e707d00c",
    "kuchen-suesses.html": "2f2c0b311697130b07b5bf012d94d8c4a27d88df",
    "lesen.html": "b4adc5cb91e769bbea0ba8ddc93f930bfa25d272",
    "schulanfang.html": "4029d7775d776e007bb99ce62ead6bdd86db2a8a",
    "fasching.html": "365d031fbb0390fde4c2f5361ffa1129adc3cfb7",
    "muttertag.html": "166a918a2db104a026f5053ccd8ed272f190d8bf",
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
            (("categories", "fahrzeuge"), ("topics", "herbst"), ("topics", "halloween"), ("topics", "weihnachten"), ("topics", "winter"), ("topics", "advent"), ("topics", "sommer"), ("topics", "fruehling"), ("topics", "ostern"), ("topics", "blumen"), ("topics", "sport"), ("topics", "einhoerner"), ("topics", "dinosaurier"), ("topics", "bauernhof"), ("topics", "obst"), ("topics", "gemuese"), ("topics", "meerestiere"), ("topics", "weltraum"), ("topics", "zahlen-lernen"), ("topics", "wildtiere"), ("topics", "buchstaben"), ("topics", "sankt-martin"), ("topics", "menschen"), ("topics", "haustiere"), ("topics", "blockwelt"), ("topics", "berufe"), ("topics", "ausschneiden"), ("topics", "tanzen"), ("topics", "autos"), ("topics", "drachen"), ("topics", "baufahrzeuge"), ("topics", "deutschland"), ("topics", "babys"), ("topics", "maerchen"), ("topics", "wetter"), ("topics", "einsatzfahrzeuge"), ("topics", "verkehrsmittel"), ("topics", "nikolaus"), ("topics", "kuchen-suesses"), ("topics", "lesen"), ("topics", "schulanfang"), ("topics", "fasching"), ("topics", "muttertag")),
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
        self.assertTrue((ROOT / "fasching.html").exists())
        self.assertTrue((ROOT / "fruehling.html").exists())
        self.assertTrue((ROOT / "ostern.html").exists())
        self.assertTrue((ROOT / "muttertag.html").exists())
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
