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
    "herbst.html": "227ade21c009da08bdc6993437beb378d44208b3",
    "halloween.html": "48c1ccb36411406ad7985e50bdedf0352458e3bb",
    "weihnachten.html": "10c104de134966624ad01a957cf7d3df28281b25",
    "winter.html": "dfa7a4af8380eb9cca724e5b3a70887f132dfc18",
    "advent.html": "8d01a3f1c34fc30ddd35d8e970902f2b74236d95",
    "sommer.html": "4d75ae1b42d5d1057351e036bf44f533c1175959",
    "fruehling.html": "3c905e85836ea9e792d60c6c3eb54ef283bb320c",
    "ostern.html": "44ffd2f8c18e2dd1a37117a83cf39b1d222eb0a1",
    "blumen.html": "a502e60f5f7f531e5baa4247228ce948c7ff5778",
    "sport.html": "83a719f011e2aae99a2a531af6e7cb9d66e0b241",
    "einhoerner.html": "3bf5566df99cfd4a3f3439c37d726a9742edf3a7",
    "dinosaurier.html": "86ab42f5858f46eb76bd73dc5b680bc01af2aaf6",
    "bauernhof.html": "59be9ed649ab6e82a609cdf0ad3bd0fa7cf39a35",
    "obst.html": "a84be292e76c8321a18bdd4a9801b149bf7766f9",
    "gemuese.html": "589e164c79eec3061461feccd42ea79fd197fe32",
    "meerestiere.html": "74abc73cb6a9f2e780f513401da98bdecc337177",
    "weltraum.html": "6f728ec2882a25e06b80b5d596dc4ba09b5d902a",
    "zahlen-lernen.html": "9e2797fddf3cb80d3938d9e61a5ca0c334e384e9",
    "wildtiere.html": "c9781deab4a0e731b46031a91b8b48901faf906c",
    "buchstaben.html": "dc4281755b84a162cc3f24d14607f23ebddc8fed",
    "sankt-martin.html": "37370e01abcb4398e44d607ce3b4611e0a2d21fd",
    "menschen.html": "e526b7ce53b396557e98b8a56fdcb38dae340ad2",
    "haustiere.html": "f718bd34fe6242be6c9b243095ea506382e6c5a0",
    "blockwelt.html": "fed68bfbadbbdef8cf34037add302a0a6131f572",
    "berufe.html": "c112f3e247b1eb11dda38bfe9ca7ee4896111f23",
    "ausschneiden.html": "7b98c47dc681237c8bd43d2f45d551a42e1d64a1",
    "tanzen.html": "d81a1afaf1b425e18fc0bbb853038df1cac939cb",
    "autos.html": "390daa70634b873928bb8b803a40b6f8e4ad35bc",
    "drachen.html": "37a9d820dbee871b7153b04ed49c93f83792bbf0",
    "baufahrzeuge.html": "65e60eb6f82b40ad3c197ce3999fa830bb4c3dd0",
    "deutschland.html": "cb08bf0a11a6de2efe4af0c08d1bb5492f0c03c5",
    "babys.html": "68ab07c7438a5eb3db0791475d693e8c7300d7cd",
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
            (("categories", "fahrzeuge"), ("topics", "herbst"), ("topics", "halloween"), ("topics", "weihnachten"), ("topics", "winter"), ("topics", "advent"), ("topics", "sommer"), ("topics", "fruehling"), ("topics", "ostern"), ("topics", "blumen"), ("topics", "sport"), ("topics", "einhoerner"), ("topics", "dinosaurier"), ("topics", "bauernhof"), ("topics", "obst"), ("topics", "gemuese"), ("topics", "meerestiere"), ("topics", "weltraum"), ("topics", "zahlen-lernen"), ("topics", "wildtiere"), ("topics", "buchstaben"), ("topics", "sankt-martin"), ("topics", "menschen"), ("topics", "haustiere"), ("topics", "blockwelt"), ("topics", "berufe"), ("topics", "ausschneiden"), ("topics", "tanzen"), ("topics", "autos"), ("topics", "drachen"), ("topics", "baufahrzeuge"), ("topics", "deutschland"), ("topics", "babys")),
        )
        self.assertEqual(set(self.manifest["categories"]), {"fahrzeuge"})
        self.assertEqual(set(self.manifest["topics"]), {"herbst", "bauernhof", "weihnachten", "dinosaurier", "weltraum", "blumen", "meerestiere", "sport", "einhoerner", "winter", "advent", "obst", "gemuese", "fasching", "fruehling", "ostern", "muttertag", "sommer", "halloween", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge", "deutschland", "babys"})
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
