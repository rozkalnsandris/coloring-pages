"""#588: source-reviewed browse-only Topic art needs no indexed route."""
from __future__ import annotations

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from validate_landing_hero_manifest import (  # noqa: E402
    ManifestValidationError, validate_data, validate_manifest_text,
)
from render_landing_hero_static import build_pages  # noqa: E402
from render_landing_hero_topic_js import render as render_browser_js  # noqa: E402


class BrowseTopicHeroArt588Tests(unittest.TestCase):
    def make_fixture(self, root: Path):
        for path in (
            "metadata/categories.json", "metadata/landing-hero.v1.json",
            "assets/fahrzeuge-topic-hero.webp",
            "assets/herbst-topic-hero.webp",
            "assets/bauernhof-topic-hero.webp",
            "assets/weihnachten-topic-hero.webp",
            "assets/dinosaurier-topic-hero.webp",
            "assets/weltraum-topic-hero.webp",
            "assets/blumen-topic-hero.webp",
            "assets/meerestiere-topic-hero.webp",
            "assets/sport-topic-hero.webp",
            "assets/einhoerner-topic-hero.webp",
            "assets/winter-topic-hero.webp",
            "assets/advent-topic-hero.webp",
            "assets/obst-topic-hero.webp",
            "assets/gemuese-topic-hero.webp",
            "assets/fasching-topic-hero.webp",
            "assets/fruehling-topic-hero.webp",
            "assets/ostern-topic-hero.webp",
            "assets/muttertag-topic-hero.webp",
            "assets/sommer-topic-hero.webp",
            "assets/halloween-topic-hero.webp",
            "assets/zahlen-lernen-topic-hero.webp",
            "assets/wildtiere-topic-hero.webp",
            "assets/buchstaben-topic-hero.webp",
            "assets/sankt-martin-topic-hero.webp",
            "assets/menschen-topic-hero.webp",
            "assets/haustiere-topic-hero.webp",
            "assets/blockwelt-topic-hero.webp",
            "assets/berufe-topic-hero.webp",
            "assets/ausschneiden-topic-hero.webp",
            "assets/tanzen-topic-hero.webp",
            "assets/autos-topic-hero.webp",
            "assets/drachen-topic-hero.webp",
            "assets/baufahrzeuge-topic-hero.webp",
            "assets/deutschland-topic-hero.webp",
            "assets/babys-topic-hero.webp",
            "assets/maerchen-topic-hero.webp",
            "assets/wetter-topic-hero.webp",
            "assets/einsatzfahrzeuge-topic-hero.webp",
            "assets/verkehrsmittel-topic-hero.webp",
            "assets/nikolaus-topic-hero.webp",
            "assets/kuchen-suesses-topic-hero.webp",
            "assets/lesen-topic-hero.webp",
            "assets/schulanfang-topic-hero.webp",
            "fahrzeuge.html", "herbst.html", "halloween.html", "sommer.html", "fruehling.html", "ostern.html", "weihnachten.html", "winter.html", "advent.html", "blumen.html", "sport.html", "einhoerner.html", "dinosaurier.html", "bauernhof.html", "obst.html", "gemuese.html", "meerestiere.html", "weltraum.html", "zahlen-lernen.html", "wildtiere.html", "buchstaben.html", "sankt-martin.html", "menschen.html", "haustiere.html", "blockwelt.html", "berufe.html", "ausschneiden.html", "tanzen.html", "autos.html", "drachen.html", "baufahrzeuge.html", "deutschland.html", "babys.html", "maerchen.html", "wetter.html", "einsatzfahrzeuge.html", "verkehrsmittel.html", "nikolaus.html", "kuchen-suesses.html", "lesen.html", "schulanfang.html", "fasching.html", "muttertag.html",
        ):
            target = root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / path, target)

        # Test-only simulated reviewed art. These bytes and synthetic approval
        # reference are never added to production source or published.
        art = (root / "assets/tierwissen-topic-hero.webp")
        shutil.copyfile(root / "assets/herbst-topic-hero.webp", art)
        metadata = json.loads(
            (root / "metadata/landing-hero.v1.json").read_text(encoding="utf-8")
        )
        record = deepcopy(metadata["topics"]["herbst"])
        record.update({
            "image": "/assets/tierwissen-topic-hero.webp",
            "intro": "Babys-Ausmalbilder für Kinder zum Entdecken.",
            "alt": "Testmotiv für eine Babyfigur",
            "provenance": "fixture-only-artwork",
            "approval_ref": "coloring-pages#999999",
        })
        record["bytes"] = art.stat().st_size
        record["sha256"] = hashlib.sha256(art.read_bytes()).hexdigest()
        metadata["topics"]["tierwissen"] = record
        (root / "metadata/landing-hero.v1.json").write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        return metadata

    def test_browse_only_art_validates_and_generates_no_html_route(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            payload = self.make_fixture(root)
            self.assertFalse((root / "tierwissen.html").exists())
            self.assertIs(validate_data(payload, root), payload)
            self.assertEqual(
                set(validate_manifest_text(
                    (root / "metadata/landing-hero.v1.json").read_text(encoding="utf-8"),
                    root,
                )["topics"]), {"herbst", "bauernhof", "weihnachten", "dinosaurier", "weltraum", "blumen", "meerestiere", "sport", "einhoerner", "winter", "advent", "obst", "gemuese", "fasching", "fruehling", "ostern", "muttertag", "sommer", "halloween", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge", "deutschland", "babys", "maerchen", "wetter", "einsatzfahrzeuge", "verkehrsmittel", "nikolaus", "kuchen-suesses", "lesen", "schulanfang", "tierwissen"},
            )
            js = render_browser_js(root)
            self.assertIn('src: "/assets/tierwissen-topic-hero.webp"', js)
            self.assertIn("Object.prototype.hasOwnProperty.call", js)
            self.assertNotIn("fetch(", js)
            self.assertEqual(
                set(build_pages(root)), {"fahrzeuge.html", "herbst.html", "halloween.html", "weihnachten.html", "winter.html", "advent.html", "sommer.html", "fruehling.html", "ostern.html", "blumen.html", "sport.html", "einhoerner.html", "dinosaurier.html", "bauernhof.html", "obst.html", "gemuese.html", "meerestiere.html", "weltraum.html", "zahlen-lernen.html", "wildtiere.html", "buchstaben.html", "sankt-martin.html", "menschen.html", "haustiere.html", "blockwelt.html", "berufe.html", "ausschneiden.html", "tanzen.html", "autos.html", "drachen.html", "menschen.html", "baufahrzeuge.html", "deutschland.html", "babys.html", "maerchen.html", "wetter.html", "einsatzfahrzeuge.html", "verkehrsmittel.html", "nikolaus.html", "kuchen-suesses.html", "lesen.html", "schulanfang.html", "fasching.html", "muttertag.html"}
            )
            for name, output in build_pages(root).items():
                self.assertEqual(
                    output, (root / name).read_text(encoding="utf-8")
                )
            self.assertFalse((root / "tierwissen.html").exists())

    def test_missing_corrupt_art_and_invalid_approval_fail(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            original = self.make_fixture(root)
            art = root / "assets/tierwissen-topic-hero.webp"
            art.unlink()
            with self.assertRaises(ManifestValidationError):
                validate_data(original, root)
            art.write_bytes(b"GIF89a")
            with self.assertRaises(ManifestValidationError):
                validate_data(original, root)
            shutil.copyfile(ROOT / "assets/herbst-topic-hero.webp", art)
            invalid = deepcopy(original)
            invalid["topics"]["tierwissen"]["approval_ref"] = ""
            with self.assertRaises(ManifestValidationError):
                validate_data(invalid, root)
            invalid = deepcopy(original)
            invalid["topics"]["tierwissen"]["image"] = "/assets/../secret.webp"
            with self.assertRaises(ManifestValidationError):
                validate_data(invalid, root)

    def test_reviewed_indexed_herbst_and_categories_still_required(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            original = self.make_fixture(root)
            (root / "herbst.html").unlink()
            with self.assertRaises(ManifestValidationError):
                validate_data(original, root)
            shutil.copyfile(ROOT / "herbst.html", root / "herbst.html")
            (root / "fahrzeuge.html").unlink()
            with self.assertRaises(ManifestValidationError):
                validate_data(original, root)

    def test_unexpected_static_topic_route_is_not_auto_generated(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            payload = self.make_fixture(root)
            # Even a valid matching new static Hero HTML must use a separate
            # reviewed indexed-route/generator migration: no implicit rollout.
            html = (root / "herbst.html").read_text(encoding="utf-8")
            record = payload["topics"]["tierwissen"]
            old = payload["topics"]["herbst"]
            page = html.replace(old["image"], record["image"]).replace(
                old["alt"], record["alt"]
            )
            (root / "tierwissen.html").write_text(page, encoding="utf-8")
            self.assertIs(validate_data(payload, root), payload)
            with self.assertRaises(ManifestValidationError):
                build_pages(root)

    def test_symlink_route_cannot_bypass_static_validation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            original = self.make_fixture(root)
            (root / "tierwissen.html").symlink_to("herbst.html")
            with self.assertRaises(ManifestValidationError):
                validate_data(original, root)

    def test_approved_browse_art_has_no_indexed_route(self):
        # Tierwissen gained an indexed copy route with the 2027-01 SEO
        # migration; it still has no approved art record in the manifest.
        self.assertTrue((ROOT / "tierwissen.html").exists())
        actual = json.loads(
            (ROOT / "metadata/landing-hero.v1.json").read_text(encoding="utf-8")
        )
        self.assertEqual(set(actual["topics"]), {"herbst", "bauernhof", "weihnachten", "dinosaurier", "weltraum", "blumen", "meerestiere", "sport", "einhoerner", "winter", "advent", "obst", "gemuese", "fasching", "fruehling", "ostern", "muttertag", "sommer", "halloween", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge", "deutschland", "babys", "maerchen", "wetter", "einsatzfahrzeuge", "verkehrsmittel", "nikolaus", "kuchen-suesses", "lesen", "schulanfang"})
        self.assertEqual(actual["topics"]["bauernhof"]["approval_ref"], "coloring-pages#594")
        self.assertTrue((ROOT / "bauernhof.html").exists())
        self.assertEqual(actual["topics"]["weihnachten"]["approval_ref"], "coloring-pages#596")
        self.assertTrue((ROOT / "weihnachten.html").exists())
        self.assertEqual(actual["topics"]["dinosaurier"]["approval_ref"], "coloring-pages#598")
        self.assertTrue((ROOT / "dinosaurier.html").exists())
        self.assertEqual(actual["topics"]["weltraum"]["approval_ref"], "coloring-pages#600")
        self.assertTrue((ROOT / "weltraum.html").exists())
        self.assertEqual(actual["topics"]["blumen"]["approval_ref"], "coloring-pages#602")
        self.assertTrue((ROOT / "blumen.html").exists())
        self.assertEqual(actual["topics"]["meerestiere"]["approval_ref"], "coloring-pages#606")
        self.assertTrue((ROOT / "meerestiere.html").exists())
        self.assertEqual(actual["topics"]["sport"]["approval_ref"], "coloring-pages#613")
        self.assertTrue((ROOT / "sport.html").exists())
        self.assertEqual(actual["topics"]["einhoerner"]["approval_ref"], "coloring-pages#615")
        self.assertTrue((ROOT / "einhoerner.html").exists())
        self.assertEqual(actual["topics"]["winter"]["approval_ref"], "coloring-pages#617")
        self.assertTrue((ROOT / "winter.html").exists())
        self.assertEqual(actual["topics"]["advent"]["approval_ref"], "coloring-pages#619")
        self.assertEqual(actual["topics"]["obst"]["approval_ref"], "coloring-pages#645")
        self.assertEqual(actual["topics"]["gemuese"]["approval_ref"], "coloring-pages#647")
        self.assertEqual(actual["topics"]["fasching"]["approval_ref"], "coloring-pages#649")
        self.assertEqual(actual["topics"]["fruehling"]["approval_ref"], "coloring-pages#651")
        self.assertEqual(actual["topics"]["ostern"]["approval_ref"], "coloring-pages#653")
        self.assertEqual(actual["topics"]["muttertag"]["approval_ref"], "coloring-pages#655")
        self.assertEqual(actual["topics"]["sommer"]["approval_ref"], "coloring-pages#657")
        self.assertEqual(actual["topics"]["halloween"]["approval_ref"], "coloring-pages#705")
        self.assertTrue((ROOT / "halloween.html").exists())
        self.assertEqual(actual["topics"]["zahlen-lernen"]["approval_ref"], "coloring-pages#722")
        self.assertTrue((ROOT / "zahlen-lernen.html").exists())
        self.assertEqual(actual["topics"]["wildtiere"]["approval_ref"], "coloring-pages#727")
        self.assertTrue((ROOT / "wildtiere.html").exists())
        self.assertEqual(actual["topics"]["buchstaben"]["approval_ref"], "coloring-pages#730")
        self.assertTrue((ROOT / "buchstaben.html").exists())
        self.assertEqual(actual["topics"]["sankt-martin"]["approval_ref"], "coloring-pages#733")
        self.assertTrue((ROOT / "sankt-martin.html").exists())
        self.assertEqual(actual["topics"]["menschen"]["approval_ref"], "coloring-pages#736")
        self.assertTrue((ROOT / "menschen.html").exists())
        self.assertEqual(actual["topics"]["haustiere"]["approval_ref"], "coloring-pages#740")
        self.assertTrue((ROOT / "haustiere.html").exists())
        self.assertEqual(actual["topics"]["blockwelt"]["approval_ref"], "coloring-pages#743")
        self.assertTrue((ROOT / "blockwelt.html").exists())
        self.assertEqual(actual["topics"]["berufe"]["approval_ref"], "coloring-pages#746")
        self.assertTrue((ROOT / "berufe.html").exists())
        self.assertTrue((ROOT / "advent.html").exists())
        self.assertTrue((ROOT / "obst.html").exists())
        self.assertTrue((ROOT / "gemuese.html").exists())
        self.assertTrue((ROOT / "fasching.html").exists())
        self.assertTrue((ROOT / "fruehling.html").exists())
        self.assertTrue((ROOT / "ostern.html").exists())
        self.assertTrue((ROOT / "muttertag.html").exists())
        self.assertTrue((ROOT / "sommer.html").exists())
        self.assertNotIn("tanzen", actual["categories"])


if __name__ == "__main__":
    unittest.main()
