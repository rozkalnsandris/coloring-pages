"""Issue #578: strict source-only Page Hero manifest contracts."""
from __future__ import annotations

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from validate_landing_hero_manifest import (  # noqa: E402
    ManifestValidationError, parse_manifest, validate_data, validate_manifest_text,
)

MANIFEST = ROOT / "metadata/landing-hero.v1.json"


class LandingHeroManifestV1Tests(unittest.TestCase):
    def setUp(self):
        self.records = json.loads(MANIFEST.read_text(encoding="utf-8"))

    def reject(self, change):
        data = deepcopy(self.records)
        change(data)
        with self.assertRaises(ManifestValidationError):
            validate_data(data, ROOT)

    def test_owner_approved_indexed_and_browse_records(self):
        self.assertEqual(set(self.records), {"schema", "categories", "topics"})
        self.assertEqual(set(self.records["categories"]), {"fahrzeuge"})
        self.assertEqual(set(self.records["topics"]), {"herbst", "bauernhof", "weihnachten", "dinosaurier", "weltraum", "blumen", "meerestiere", "sport", "einhoerner", "winter", "advent", "obst", "gemuese", "fasching", "fruehling", "ostern", "muttertag", "sommer", "halloween", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge", "deutschland", "babys", "maerchen", "wetter", "einsatzfahrzeuge", "verkehrsmittel", "nikolaus", "kuchen-suesses", "lesen", "schulanfang"})
        fahrzeuge = self.records["categories"]["fahrzeuge"]
        herbst = self.records["topics"]["herbst"]
        self.assertEqual((fahrzeuge["width"], fahrzeuge["height"], fahrzeuge["bytes"]),
                         (1755, 896, 163810))
        self.assertEqual((herbst["width"], herbst["height"], herbst["bytes"]),
                         (1755, 896, 119446))
        self.assertEqual(fahrzeuge["approval_ref"], "coloring-pages#573")
        self.assertEqual(herbst["approval_ref"], "coloring-pages#567")
        bauernhof = self.records["topics"]["bauernhof"]
        self.assertEqual((bauernhof["width"], bauernhof["height"], bauernhof["bytes"]), (1755, 896, 164350))
        self.assertEqual(bauernhof["approval_ref"], "coloring-pages#594")
        self.assertEqual(bauernhof["sha256"], "633c9565de757b6f0afaced8371ba5209fbb9dd3c41593441679450a98c51665")
        weihnachten = self.records["topics"]["weihnachten"]
        self.assertEqual((weihnachten["width"], weihnachten["height"], weihnachten["bytes"]), (1755, 896, 163468))
        self.assertEqual(weihnachten["approval_ref"], "coloring-pages#596")
        self.assertEqual(weihnachten["sha256"], "b5aaa55e6f9180a1dcd4bfceb03ba6285332390a0ad6c75bae819d8d6b34d1da")
        dinosaurier = self.records["topics"]["dinosaurier"]
        self.assertEqual((dinosaurier["width"], dinosaurier["height"], dinosaurier["bytes"]), (1755, 896, 163254))
        self.assertEqual(dinosaurier["approval_ref"], "coloring-pages#598")
        self.assertEqual(dinosaurier["sha256"], "93499504ac0f6fd5bc8abb12b5f733e2b9e87267a1b9a797ac8f8f8db4ec37c6")
        weltraum = self.records["topics"]["weltraum"]
        self.assertEqual((weltraum["width"], weltraum["height"], weltraum["bytes"]), (1755, 896, 120192))
        self.assertEqual(weltraum["approval_ref"], "coloring-pages#600")
        self.assertEqual(weltraum["sha256"], "e57be01a232ab2bb92ef6394e5bc4ec47728f49c41653e1c5b183733367f4e56")
        blumen = self.records["topics"]["blumen"]
        self.assertEqual((blumen["width"], blumen["height"], blumen["bytes"]), (1755, 896, 131766))
        self.assertEqual(blumen["approval_ref"], "coloring-pages#602")
        self.assertEqual(blumen["sha256"], "7dfe66b03e8329c49fa8290e80006a7ca882cb86a11c77da732d11cd1b0f8179")
        meerestiere = self.records["topics"]["meerestiere"]
        self.assertEqual((meerestiere["width"], meerestiere["height"], meerestiere["bytes"]), (1755, 896, 183682))
        self.assertEqual(meerestiere["approval_ref"], "coloring-pages#606")
        self.assertEqual(meerestiere["sha256"], "88f88897806fa4de0a8ee6de4605707c8b08c159d5bba8c6d7ae967cfb86070b")
        sport = self.records["topics"]["sport"]
        self.assertEqual((sport["width"], sport["height"], sport["bytes"]), (1755, 896, 217948))
        self.assertEqual(sport["approval_ref"], "coloring-pages#613")
        self.assertEqual(sport["sha256"], "5d9d601525d8b63f3505841d289ec62282270fbf8f67bafd2e3a7860032696f9")
        einhoerner = self.records["topics"]["einhoerner"]
        self.assertEqual((einhoerner["width"], einhoerner["height"], einhoerner["bytes"]), (1755, 896, 224144))
        self.assertEqual(einhoerner["approval_ref"], "coloring-pages#615")
        self.assertEqual(einhoerner["sha256"], "c2a995c219d126c14cfa6b35454f5cf0192820a89b3cb36446566cb7d68ee294")
        winter = self.records["topics"]["winter"]
        self.assertEqual((winter["width"], winter["height"], winter["bytes"]), (1755, 896, 180328))
        self.assertEqual(winter["approval_ref"], "coloring-pages#617")
        self.assertEqual(winter["sha256"], "402ac180590351e93c8729769344e745f8185752c97aba21985a543130d9e9e3")
        advent = self.records["topics"]["advent"]
        self.assertEqual((advent["width"], advent["height"], advent["bytes"]), (1755, 896, 191818))
        self.assertEqual(advent["approval_ref"], "coloring-pages#619")
        self.assertEqual(advent["sha256"], "ae442cd34ea9feead220a1bd17eb5bf84c1a38f4be126dd8371251f5b54c5960")
        obst = self.records["topics"]["obst"]
        self.assertEqual((obst["width"], obst["height"], obst["bytes"]), (1755, 896, 198078))
        self.assertEqual(obst["approval_ref"], "coloring-pages#645")
        self.assertEqual(obst["sha256"], "c4f1a72fc2e04d6874e81b7fc1db99f71754fb28ddb0faa974aa12e2e11283d1")
        gemuese = self.records["topics"]["gemuese"]
        self.assertEqual((gemuese["width"], gemuese["height"], gemuese["bytes"]), (1755, 896, 195282))
        self.assertEqual(gemuese["approval_ref"], "coloring-pages#647")
        self.assertEqual(gemuese["sha256"], "2e5794356498fb30bc6c1de092f0461d0b059086a5768b3af03483212eb2054f")
        fasching = self.records["topics"]["fasching"]
        self.assertEqual((fasching["width"], fasching["height"], fasching["bytes"]), (1755, 896, 186492))
        self.assertEqual(fasching["approval_ref"], "coloring-pages#649")
        self.assertEqual(fasching["sha256"], "c405a8f1fd9f8abdcdddcd051847cd5bb589a4f27ec9622c287b5fef6902601b")
        fruehling = self.records["topics"]["fruehling"]
        self.assertEqual((fruehling["width"], fruehling["height"], fruehling["bytes"]), (1755, 896, 195436))
        self.assertEqual(fruehling["approval_ref"], "coloring-pages#651")
        self.assertEqual(fruehling["sha256"], "0cd20869e0928fcc79a230a35f4b28edd87e2728407c1326e11db580700de503")
        ostern = self.records["topics"]["ostern"]
        self.assertEqual((ostern["width"], ostern["height"], ostern["bytes"]), (1755, 896, 211394))
        self.assertEqual(ostern["approval_ref"], "coloring-pages#653")
        self.assertEqual(ostern["sha256"], "dfdfe74b99d79ac98de52ba6b992d498957bf91ca6683498587b1f21232758ba")
        muttertag = self.records["topics"]["muttertag"]
        self.assertEqual((muttertag["width"], muttertag["height"], muttertag["bytes"]), (1755, 896, 195886))
        self.assertEqual(muttertag["approval_ref"], "coloring-pages#655")
        self.assertEqual(muttertag["sha256"], "8baf13cc06236ae88ef99d87056878836a9846cb7cafe580f110ba62e81b32c9")
        sommer = self.records["topics"]["sommer"]
        self.assertEqual((sommer["width"], sommer["height"], sommer["bytes"]), (1755, 896, 151686))
        self.assertEqual(sommer["approval_ref"], "coloring-pages#657")
        self.assertEqual(sommer["sha256"], "7de6ca7f213f740e209489748b7b8c88b472109d284e1a3b452d0ba80056e0bf")
        halloween = self.records["topics"]["halloween"]
        self.assertEqual((halloween["width"], halloween["height"], halloween["bytes"]), (1755, 896, 149358))
        self.assertEqual(halloween["approval_ref"], "coloring-pages#705")
        self.assertEqual(halloween["sha256"], "13dc3294182420063c13a17876780a74d8b63bba4f85606c950a025e22f26fc5")
        self.assertEqual(fahrzeuge["sha256"], "5cf25e6cdd6a5b719f8f8c34577d3e9cba28b6b3a3c71199b24559855d9575b5")
        self.assertEqual(herbst["sha256"], "d077de2efb5b291cf41140722958aa771fea6bd716da387a37458af700b0ad74")

    def test_source_assets_and_rendered_html_match(self):
        self.assertIs(validate_data(self.records, ROOT), self.records)
        self.assertEqual(validate_manifest_text(MANIFEST.read_text(encoding="utf-8")), self.records)

    def test_cli_validates_without_mutation(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "tools/validate_landing_hero_manifest.py")],
            cwd=ROOT, capture_output=True, text=True, timeout=15, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("source-only", result.stdout)

    def test_duplicate_json_keys_rejected_at_all_levels(self):
        raw = MANIFEST.read_text(encoding="utf-8")
        self.assertIn('"schema":', raw)
        duplicated = raw.replace('"schema":', '"schema": "duplicate", "schema":', 1)
        with self.assertRaises(ManifestValidationError):
            parse_manifest(duplicated)
        duplicated_nested = raw.replace('"width": 1755', '"width": 2, "width": 1755', 1)
        with self.assertRaises(ManifestValidationError):
            validate_manifest_text(duplicated_nested)

    def test_invalid_json_and_nonfinite_values(self):
        for raw in ('{', '{"schema": NaN, "categories": {}, "topics": {}}'):
            with self.subTest(raw=raw), self.assertRaises(ManifestValidationError):
                validate_manifest_text(raw)

    def test_root_unknown_key_and_missing_namespace(self):
        self.reject(lambda d: d.update({"other": {}}))
        self.reject(lambda d: d.pop("topics"))
        self.reject(lambda d: d.update({"schema": "other"}))
        self.reject(lambda d: d.update({"categories": []}))

    def test_rejects_entry_unknown_key_and_missing_field(self):
        self.reject(lambda d: d["categories"]["fahrzeuge"].update({"extra": "x"}))
        self.reject(lambda d: d["topics"]["herbst"].pop("approval_ref"))
        self.reject(lambda d: d["categories"]["fahrzeuge"].pop("sha256"))

    def test_rejects_invalid_ids_and_category_seed_membership(self):
        self.reject(lambda d: d["categories"].update({"Unknown": d["categories"].pop("fahrzeuge")}))
        self.reject(lambda d: d["categories"].update({"unknown": d["categories"].pop("fahrzeuge")}))
        self.reject(lambda d: d["topics"].update({"../herbst": d["topics"].pop("herbst")}))

    def test_unapproved_or_unavailable_topic_never_creates_art(self):
        def add_unapproved(d):
            new = deepcopy(d["topics"]["herbst"])
            new["image"] = "/assets/babys-topic-hero.webp"
            new["approval_ref"] = ""
            d["topics"]["babys"] = new
        self.reject(add_unapproved)

    def test_asset_urls_and_slug_path_are_closed(self):
        for url in (
            "https://example.com/a.webp", "/assets/../secret.webp",
            "/assets/tiere-topic-hero.webp", "data:image/webp;base64,AA",
            "/assets/herbst-topic-hero.webp?preview=1",
        ):
            with self.subTest(url=url):
                self.reject(lambda d: d["topics"]["herbst"].update({"image": url}))

    def test_rejects_wrong_digest_dimensions_size_or_types(self):
        for key, value in (
            ("bytes", 119445), ("bytes", True), ("width", 1754),
            ("height", 0), ("height", "896"), ("sha256", "a" * 64),
            ("sha256", "BAD"),
        ):
            with self.subTest(key=key, value=value):
                self.reject(lambda d: d["topics"]["herbst"].update({key: value}))

    def test_alt_intro_and_evidence_must_be_source_safe(self):
        for key, value in (
            ("alt", "<img>"), ("alt", ""), ("alt", "a" * 181),
            ("intro", "<script>"), ("intro", "a" * 301),
            ("provenance", "../private"), ("approval_ref", "unknown#567"),
            ("approval_ref", ""), ("approval_ref", "coloring-pages#0"),
        ):
            with self.subTest(key=key):
                self.reject(lambda d: d["topics"]["herbst"].update({key: value}))

    def local_copy(self, destination: Path):
        (destination / "metadata").mkdir()
        (destination / "assets").mkdir()
        for name in ("categories.json",):
            shutil.copyfile(ROOT / "metadata" / name, destination / "metadata" / name)
        for name in ("herbst", "fahrzeuge"):
            shutil.copyfile(ROOT / (name + ".html"), destination / (name + ".html"))
            shutil.copyfile(ROOT / "assets" / (name + "-topic-hero.webp"),
                            destination / "assets" / (name + "-topic-hero.webp"))
        shutil.copyfile(ROOT / "assets/bauernhof-topic-hero.webp",
                        destination / "assets/bauernhof-topic-hero.webp")
        shutil.copyfile(ROOT / "assets/weihnachten-topic-hero.webp",
                        destination / "assets/weihnachten-topic-hero.webp")
        shutil.copyfile(ROOT / "assets/dinosaurier-topic-hero.webp",
                        destination / "assets/dinosaurier-topic-hero.webp")
        shutil.copyfile(ROOT / "assets/weltraum-topic-hero.webp",
                        destination / "assets/weltraum-topic-hero.webp")
        shutil.copyfile(ROOT / "assets/blumen-topic-hero.webp",
                        destination / "assets/blumen-topic-hero.webp")
        shutil.copyfile(ROOT / "assets/meerestiere-topic-hero.webp",
                        destination / "assets/meerestiere-topic-hero.webp")
        shutil.copyfile(ROOT / "assets/sport-topic-hero.webp",
                        destination / "assets/sport-topic-hero.webp")
        shutil.copyfile(ROOT / "assets/einhoerner-topic-hero.webp",
                        destination / "assets/einhoerner-topic-hero.webp")
        shutil.copyfile(ROOT / "assets/winter-topic-hero.webp",
                        destination / "assets/winter-topic-hero.webp")
        shutil.copyfile(ROOT / "assets/advent-topic-hero.webp",
                        destination / "assets/advent-topic-hero.webp")
        shutil.copyfile(ROOT / "assets/obst-topic-hero.webp",
                        destination / "assets/obst-topic-hero.webp")
        shutil.copyfile(ROOT / "assets/gemuese-topic-hero.webp",
                        destination / "assets/gemuese-topic-hero.webp")
        shutil.copyfile(ROOT / "assets/fasching-topic-hero.webp",
                        destination / "assets/fasching-topic-hero.webp")
        shutil.copyfile(ROOT / "assets/fruehling-topic-hero.webp",
                        destination / "assets/fruehling-topic-hero.webp")
        shutil.copyfile(ROOT / "assets/ostern-topic-hero.webp",
                        destination / "assets/ostern-topic-hero.webp")
        shutil.copyfile(ROOT / "assets/muttertag-topic-hero.webp",
                        destination / "assets/muttertag-topic-hero.webp")
        shutil.copyfile(ROOT / "assets/sommer-topic-hero.webp",
                        destination / "assets/sommer-topic-hero.webp")
        shutil.copyfile(ROOT / "assets/halloween-topic-hero.webp",
                        destination / "assets/halloween-topic-hero.webp")
        shutil.copyfile(ROOT / "assets/zahlen-lernen-topic-hero.webp",
                        destination / "assets/zahlen-lernen-topic-hero.webp")
        shutil.copyfile(ROOT / "assets/wildtiere-topic-hero.webp",
                        destination / "assets/wildtiere-topic-hero.webp")
        shutil.copyfile(ROOT / "assets/buchstaben-topic-hero.webp",
                        destination / "assets/buchstaben-topic-hero.webp")
        shutil.copyfile(ROOT / "assets/sankt-martin-topic-hero.webp",
                        destination / "assets/sankt-martin-topic-hero.webp")
        shutil.copyfile(ROOT / "assets/menschen-topic-hero.webp",
                        destination / "assets/menschen-topic-hero.webp")
        shutil.copyfile(ROOT / "assets/haustiere-topic-hero.webp",
                        destination / "assets/haustiere-topic-hero.webp")

    def test_missing_and_corrupted_asset_fail_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.local_copy(root)
            image = root / "assets/herbst-topic-hero.webp"
            image.unlink()
            with self.assertRaises(ManifestValidationError):
                validate_data(self.records, root)
            image.write_bytes(b"GIF89a")
            fake = deepcopy(self.records)
            fake["topics"]["herbst"]["bytes"] = 6
            fake["topics"]["herbst"]["sha256"] = hashlib.sha256(b"GIF89a").hexdigest()
            with self.assertRaises(ManifestValidationError):
                validate_data(fake, root)

    def test_mismatched_current_html_alt_or_size_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.local_copy(root)
            page = root / "herbst.html"
            content = page.read_text(encoding="utf-8")
            self.assertIn('alt="Ausmalwiese-Hund mit Kürbissen', content)
            page.write_text(content.replace('alt="Ausmalwiese-Hund mit Kürbissen',
                                            'alt="Falscher Hund mit Kürbissen', 1),
                            encoding="utf-8")
            with self.assertRaises(ManifestValidationError):
                validate_data(self.records, root)

    def test_manifest_cannot_create_runtime_topic_or_seo_route(self):
        self.assertNotIn("tierwissen", self.records["topics"])
        self.assertIn("bauernhof", self.records["topics"])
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
        self.assertTrue((ROOT / "wildtiere.html").exists())
        self.assertTrue((ROOT / "buchstaben.html").exists())
        self.assertTrue((ROOT / "sankt-martin.html").exists())
        self.assertTrue((ROOT / "menschen.html").exists())
        self.assertTrue((ROOT / "haustiere.html").exists())
        self.assertEqual(set(self.records["topics"]), {"herbst", "bauernhof", "weihnachten", "dinosaurier", "weltraum", "blumen", "meerestiere", "sport", "einhoerner", "winter", "advent", "obst", "gemuese", "fasching", "fruehling", "ostern", "muttertag", "sommer", "halloween", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge", "deutschland", "babys", "maerchen", "wetter", "einsatzfahrzeuge", "verkehrsmittel", "nikolaus", "kuchen-suesses", "lesen", "schulanfang"})
        for page in ("herbst.html", "fahrzeuge.html", "halloween.html"):
            html = (ROOT / page).read_text(encoding="utf-8")
            self.assertNotIn("landing-hero.v1.json", html)
        self.assertNotIn("landing-hero.v1.json",
                         (ROOT / "js/topic-hero-content.js").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
