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
    "fahrzeuge.html": "60dcd197bb7dd48f22a40ce3f9731186ebd23386",
    "herbst.html": "1ec51ecf5f42a9ad4ee02935f0c88a8866fcd257",
    "halloween.html": "7080ca5af2395e3b92a6b72bf3ba1927ce09eff0",
    "weihnachten.html": "5866def56f69e23727c7a012848b0723c887bc36",
    "winter.html": "1c6b99dfd5e2745aef21e26e94104df48cf2e929",
    "advent.html": "040b07d552a057d8285ea5b7f40fed4453bdb3de",
    "sommer.html": "5ed5327d14b380419ff179472faa8826fbefb6ad",
    "fruehling.html": "e3903f50d1a850ba3c66a763c9c2a34dbf97a85f",
    "ostern.html": "5c73d4c4cb5bab589e4ec0205b8452a1c5ba05e0",
    "blumen.html": "e8c9f1306820db5b62204300f58745a9ca26beb6",
    "sport.html": "0e5768cd7e8eb286be96a3d33ba2107aa3cb78aa",
    "einhoerner.html": "049e6a141516f100b4bf93b969fa072e5b0c7f9c",
    "dinosaurier.html": "96d79bd51f9137030ed162a3a869d6ca1601f8e1",
    "bauernhof.html": "3d9d3d724dfa0bc4f80bd9ae6e98ccfe0a9e3141",
    "obst.html": "7ee065322e02197d3742075bb062232a5b0094d0",
    "gemuese.html": "4d471314e565782978083dc6247ae8f06859c0c6",
    "meerestiere.html": "a750df1f94f4c65843d49ec51c6c06d4625d606a",
    "weltraum.html": "ef570e794c578a9d94d5a36fa76bf25a51dba024",
    "zahlen-lernen.html": "fa7f3c7b86e6b1b7c8483bd676701893f036ed60",
    "wildtiere.html": "30d4468f6533d07cbf9e52be5fc287add1ed69ec",
    "buchstaben.html": "3730260ef733e639999976dc3fdee2ef08823621",
    "sankt-martin.html": "64f4a4af57ebd9606eb0e1b68925bd730ba0546a",
    "menschen.html": "e1451faecbe80c676bee6bf9115d7eca463d3edf",
    "haustiere.html": "83228725becc2d0d2b6f760adb346e40f68af80e",
    "blockwelt.html": "493848051ca4ce95f7ae2c9222f3a1f8bc407899",
    "berufe.html": "522df7e4f487431d643f4c1363be4ad015f27e12",
    "ausschneiden.html": "1e14f520c1c117c6c62b7274e6350eddedf29bcd",
    "tanzen.html": "cc3070d2ffe9410a98c20ec39ffa4f04209dbb78",
    "autos.html": "a62070458e0aec994ab171cb847d63308f4379a8",
    "drachen.html": "b49e8054b26ad021af5c1ee097294b27b6c34170",
    "baufahrzeuge.html": "8b2c443e58fcee42651fe35f4a8dac5bb03d3be4",
    "deutschland.html": "a62def700321b36ddb08644a735d623b694e35cf",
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
            (("categories", "fahrzeuge"), ("topics", "herbst"), ("topics", "halloween"), ("topics", "weihnachten"), ("topics", "winter"), ("topics", "advent"), ("topics", "sommer"), ("topics", "fruehling"), ("topics", "ostern"), ("topics", "blumen"), ("topics", "sport"), ("topics", "einhoerner"), ("topics", "dinosaurier"), ("topics", "bauernhof"), ("topics", "obst"), ("topics", "gemuese"), ("topics", "meerestiere"), ("topics", "weltraum"), ("topics", "zahlen-lernen"), ("topics", "wildtiere"), ("topics", "buchstaben"), ("topics", "sankt-martin"), ("topics", "menschen"), ("topics", "haustiere"), ("topics", "blockwelt"), ("topics", "berufe"), ("topics", "ausschneiden"), ("topics", "tanzen"), ("topics", "autos"), ("topics", "drachen"), ("topics", "baufahrzeuge"), ("topics", "deutschland")),
        )
        self.assertEqual(set(self.manifest["categories"]), {"fahrzeuge"})
        self.assertEqual(set(self.manifest["topics"]), {"herbst", "bauernhof", "weihnachten", "dinosaurier", "weltraum", "blumen", "meerestiere", "sport", "einhoerner", "winter", "advent", "obst", "gemuese", "fasching", "fruehling", "ostern", "muttertag", "sommer", "halloween", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge", "deutschland"})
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
