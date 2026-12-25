"""#582: source-manifest generated Topic Hero adapter, no runtime Topic invention."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from render_landing_hero_topic_js import render  # noqa: E402


class GeneratedTopicHero582Tests(unittest.TestCase):
    def test_generated_file_is_exact_reviewed_manifest_projection(self):
        js = (ROOT / "js/topic-hero-content.js").read_text(encoding="utf-8")
        self.assertEqual(js, render(ROOT))
        self.assertEqual(js.count("image: Object.freeze("), 36)
        self.assertIn("Object.prototype.hasOwnProperty.call", js)
        self.assertNotIn("fetch(", js)
        self.assertNotIn("landing-hero.v1.json", js)

    def test_check_mode_is_read_only_and_successful(self):
        target = ROOT / "js/topic-hero-content.js"
        before = hashlib.sha256(target.read_bytes()).hexdigest()
        check = subprocess.run(
            [sys.executable, "tools/render_landing_hero_topic_js.py", "--check"],
            cwd=ROOT, capture_output=True, text=True, timeout=20, check=False,
        )
        self.assertEqual(check.returncode, 0, check.stderr)
        self.assertEqual(hashlib.sha256(target.read_bytes()).hexdigest(), before)

    def test_runtime_approved_herbst_and_safe_unknown_fallback(self):
        source = ROOT / "js/topic-hero-content.js"
        subprocess.run(["node", "--check", str(source)], cwd=ROOT, check=True, timeout=15)
        script = r"""
const fs = require("node:fs");
const vm = require("node:vm");
const context = {globalThis: {}};
vm.runInNewContext(fs.readFileSync("js/topic-hero-content.js", "utf8"), context);
const api = context.globalThis.AusmalTopicHero;
console.log(JSON.stringify({
  schema: api.schema,
  herbst: api.get("herbst"),
  bauernhof: api.get("bauernhof"),
  weihnachten: api.get("weihnachten"),
  dinosaurier: api.get("dinosaurier"),
  weltraum: api.get("weltraum"),
  blumen: api.get("blumen"),
  meerestiere: api.get("meerestiere"),
  sport: api.get("sport"),
  einhoerner: api.get("einhoerner"),
  winter: api.get("winter"),
  advent: api.get("advent"),
  obst: api.get("obst"),
  gemuese: api.get("gemuese"),
  fasching: api.get("fasching"),
  fruehling: api.get("fruehling"),
  ostern: api.get("ostern"),
  muttertag: api.get("muttertag"),
  sommer: api.get("sommer"),
  halloween: api.get("halloween"),
  zahlen: api.get("zahlen-lernen"),
  wildtiere: api.get("wildtiere"),
  buchstaben: api.get("buchstaben"),
  sanktMartin: api.get("sankt-martin"),
  menschen: api.get("menschen"),
  haustiere: api.get("haustiere"),
  blockwelt: api.get("blockwelt"),
  berufe: api.get("berufe"),
  ausschneiden: api.get("ausschneiden"),
  tanzen: api.get("tanzen"),
  einsatzfahrzeuge: api.get("einsatzfahrzeuge"),
  invalid: api.get("../herbst"),
  prototype: api.get("constructor"),
}));
"""
        result = subprocess.run(
            ["node", "-e", script], cwd=ROOT, capture_output=True,
            text=True, timeout=20, check=True,
        )
        payload = json.loads(result.stdout)
        manifest = json.loads((ROOT / "metadata/landing-hero.v1.json").read_text(encoding="utf-8"))
        expected = manifest["topics"]["herbst"]
        self.assertEqual(payload["schema"], "rozkalns.ausmalwiese.topic-hero.v1")
        self.assertEqual(payload["herbst"]["intro"], expected["intro"])
        self.assertEqual(payload["herbst"]["image"]["src"], expected["image"])
        for key in ("width", "height", "alt", "sha256", "provenance", "approval_ref"):
            self.assertEqual(payload["herbst"]["image"][key], expected[key])
        bauernhof = manifest["topics"]["bauernhof"]
        self.assertEqual(payload["bauernhof"]["intro"], bauernhof["intro"])
        for key in ("image", "width", "height", "alt", "sha256", "provenance", "approval_ref"):
            field = "src" if key == "image" else key
            self.assertEqual(payload["bauernhof"]["image"][field], bauernhof[key])
        weihnachten = manifest["topics"]["weihnachten"]
        self.assertEqual(payload["weihnachten"]["intro"], weihnachten["intro"])
        for key in ("image", "width", "height", "alt", "sha256", "provenance", "approval_ref"):
            field = "src" if key == "image" else key
            self.assertEqual(payload["weihnachten"]["image"][field], weihnachten[key])
        dinosaurier = manifest["topics"]["dinosaurier"]
        self.assertEqual(payload["dinosaurier"]["intro"], dinosaurier["intro"])
        for key in ("image", "width", "height", "alt", "sha256", "provenance", "approval_ref"):
            field = "src" if key == "image" else key
            self.assertEqual(payload["dinosaurier"]["image"][field], dinosaurier[key])
        weltraum = manifest["topics"]["weltraum"]
        self.assertEqual(payload["weltraum"]["intro"], weltraum["intro"])
        for key in ("image", "width", "height", "alt", "sha256", "provenance", "approval_ref"):
            field = "src" if key == "image" else key
            self.assertEqual(payload["weltraum"]["image"][field], weltraum[key])
        blumen = manifest["topics"]["blumen"]
        self.assertEqual(payload["blumen"]["intro"], blumen["intro"])
        for key in ("image", "width", "height", "alt", "sha256", "provenance", "approval_ref"):
            field = "src" if key == "image" else key
            self.assertEqual(payload["blumen"]["image"][field], blumen[key])
        meerestiere = manifest["topics"]["meerestiere"]
        self.assertEqual(payload["meerestiere"]["intro"], meerestiere["intro"])
        for key in ("image", "width", "height", "alt", "sha256", "provenance", "approval_ref"):
            field = "src" if key == "image" else key
            self.assertEqual(payload["meerestiere"]["image"][field], meerestiere[key])
        sport = manifest["topics"]["sport"]
        self.assertEqual(payload["sport"]["intro"], sport["intro"])
        for key in ("image", "width", "height", "alt", "sha256", "provenance", "approval_ref"):
            field = "src" if key == "image" else key
            self.assertEqual(payload["sport"]["image"][field], sport[key])
        einhoerner = manifest["topics"]["einhoerner"]
        self.assertEqual(payload["einhoerner"]["intro"], einhoerner["intro"])
        for key in ("image", "width", "height", "alt", "sha256", "provenance", "approval_ref"):
            field = "src" if key == "image" else key
            self.assertEqual(payload["einhoerner"]["image"][field], einhoerner[key])
        winter = manifest["topics"]["winter"]
        self.assertEqual(payload["winter"]["intro"], winter["intro"])
        for key in ("image", "width", "height", "alt", "sha256", "provenance", "approval_ref"):
            field = "src" if key == "image" else key
            self.assertEqual(payload["winter"]["image"][field], winter[key])
        advent = manifest["topics"]["advent"]
        self.assertEqual(payload["advent"]["intro"], advent["intro"])
        for key in ("image", "width", "height", "alt", "sha256", "provenance", "approval_ref"):
            field = "src" if key == "image" else key
            self.assertEqual(payload["advent"]["image"][field], advent[key])
        obst = manifest["topics"]["obst"]
        self.assertEqual(payload["obst"]["intro"], obst["intro"])
        for key in ("image", "width", "height", "alt", "sha256", "provenance", "approval_ref"):
            field = "src" if key == "image" else key
            self.assertEqual(payload["obst"]["image"][field], obst[key])
        gemuese = manifest["topics"]["gemuese"]
        self.assertEqual(payload["gemuese"]["intro"], gemuese["intro"])
        for key in ("image", "width", "height", "alt", "sha256", "provenance", "approval_ref"):
            field = "src" if key == "image" else key
            self.assertEqual(payload["gemuese"]["image"][field], gemuese[key])
        fasching = manifest["topics"]["fasching"]
        self.assertEqual(payload["fasching"]["intro"], fasching["intro"])
        for key in ("image", "width", "height", "alt", "sha256", "provenance", "approval_ref"):
            field = "src" if key == "image" else key
            self.assertEqual(payload["fasching"]["image"][field], fasching[key])
        fruehling = manifest["topics"]["fruehling"]
        self.assertEqual(payload["fruehling"]["intro"], fruehling["intro"])
        for key in ("image", "width", "height", "alt", "sha256", "provenance", "approval_ref"):
            field = "src" if key == "image" else key
            self.assertEqual(payload["fruehling"]["image"][field], fruehling[key])
        ostern = manifest["topics"]["ostern"]
        self.assertEqual(payload["ostern"]["intro"], ostern["intro"])
        for key in ("image", "width", "height", "alt", "sha256", "provenance", "approval_ref"):
            field = "src" if key == "image" else key
            self.assertEqual(payload["ostern"]["image"][field], ostern[key])
        muttertag = manifest["topics"]["muttertag"]
        self.assertEqual(payload["muttertag"]["intro"], muttertag["intro"])
        for key in ("image", "width", "height", "alt", "sha256", "provenance", "approval_ref"):
            field = "src" if key == "image" else key
            self.assertEqual(payload["muttertag"]["image"][field], muttertag[key])
        sommer = manifest["topics"]["sommer"]
        self.assertEqual(payload["sommer"]["intro"], sommer["intro"])
        for key in ("image", "width", "height", "alt", "sha256", "provenance", "approval_ref"):
            field = "src" if key == "image" else key
            self.assertEqual(payload["sommer"]["image"][field], sommer[key])
        halloween = manifest["topics"]["halloween"]
        self.assertEqual(payload["halloween"]["intro"], halloween["intro"])
        for key in ("image", "width", "height", "alt", "sha256", "provenance", "approval_ref"):
            field = "src" if key == "image" else key
            self.assertEqual(payload["halloween"]["image"][field], halloween[key])
        zahlen = manifest["topics"]["zahlen-lernen"]
        self.assertEqual(payload["zahlen"]["intro"], zahlen["intro"])
        for key in ("image", "width", "height", "alt", "sha256", "provenance", "approval_ref"):
            field = "src" if key == "image" else key
            self.assertEqual(payload["zahlen"]["image"][field], zahlen[key])
        wildtiere = manifest["topics"]["wildtiere"]
        self.assertEqual(payload["wildtiere"]["intro"], wildtiere["intro"])
        for key in ("image", "width", "height", "alt", "sha256", "provenance", "approval_ref"):
            field = "src" if key == "image" else key
            self.assertEqual(payload["wildtiere"]["image"][field], wildtiere[key])
        buchstaben = manifest["topics"]["buchstaben"]
        self.assertEqual(payload["buchstaben"]["intro"], buchstaben["intro"])
        sankt_martin = manifest["topics"]["sankt-martin"]
        self.assertEqual(payload["sanktMartin"]["intro"], sankt_martin["intro"])
        for key in ("image", "width", "height", "alt", "sha256", "provenance", "approval_ref"):
            field = "src" if key == "image" else key
            self.assertEqual(payload["sanktMartin"]["image"][field], sankt_martin[key])
        menschen = manifest["topics"]["menschen"]
        self.assertEqual(payload["menschen"]["intro"], menschen["intro"])
        for key in ("image", "width", "height", "alt", "sha256", "provenance", "approval_ref"):
            field = "src" if key == "image" else key
            self.assertEqual(payload["menschen"]["image"][field], menschen[key])
        haustiere = manifest["topics"]["haustiere"]
        self.assertEqual(payload["haustiere"]["intro"], haustiere["intro"])
        for key in ("image", "width", "height", "alt", "sha256", "provenance", "approval_ref"):
            field = "src" if key == "image" else key
            self.assertEqual(payload["haustiere"]["image"][field], haustiere[key])
        blockwelt = manifest["topics"]["blockwelt"]
        self.assertEqual(payload["blockwelt"]["intro"], blockwelt["intro"])
        for key in ("image", "width", "height", "alt", "sha256", "provenance", "approval_ref"):
            field = "src" if key == "image" else key
            self.assertEqual(payload["blockwelt"]["image"][field], blockwelt[key])
        for key in ("image", "width", "height", "alt", "sha256", "provenance", "approval_ref"):
            field = "src" if key == "image" else key
            self.assertEqual(payload["buchstaben"]["image"][field], buchstaben[key])
        for key in ("einsatzfahrzeuge", "invalid", "prototype"):
            self.assertIsNone(payload[key])

    def test_versioned_single_script_and_initial_html_preserved(self):
        js = (ROOT / "js/topic-hero-content.js").read_bytes()
        home = (ROOT / "index.html").read_text(encoding="utf-8")
        digest = hashlib.sha256(js).hexdigest()[:16]
        self.assertIn(f'js/topic-hero-content.js?v={digest}', home)
        self.assertEqual(home.count('src="js/topic-hero-content.js?v='), 1)
        for route, art in (("herbst", "herbst"), ("fahrzeuge", "fahrzeuge")):
            html = (ROOT / (route + ".html")).read_text(encoding="utf-8")
            self.assertIn(f'src="/assets/{art}-topic-hero.webp"', html)
            self.assertIn(f'canonical" href="https://ausmalwiese.de/{route}"', html)
            self.assertEqual(html.count('<h1 id="category-title">'), 1)


if __name__ == "__main__":
    unittest.main()
