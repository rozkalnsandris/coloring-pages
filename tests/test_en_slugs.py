"""Contract for the English public slugs (2026-12-25).

The German slug stays the internal catalogue/admin identity. Only the
English public path changes, driven by EN_PATHS in
tools/coloring-pages-sitemap (the single source of truth, read by
tools/build_english.py as well). German URLs must not move, and every
changed English route needs a permanent redirect from its old path.
"""

import re
import runpy
import shutil
import tempfile
import unittest
from pathlib import Path

from tools.build_english import EN_PAGES, PAGES, build

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://ausmalwiese.de"
GENERATOR = runpy.run_path(str(ROOT / "tools" / "coloring-pages-sitemap"))
EN_PATHS = GENERATOR["EN_PATHS"]
STATIC_PATHS = GENERATOR["STATIC_PATHS"]

# The German static URL set as published before the slug change.
DE_STATIC_URLS = [
    "https://ausmalwiese.de/",
    "https://ausmalwiese.de/kita",
    "https://ausmalwiese.de/tiere",
    "https://ausmalwiese.de/fahrzeuge",
    "https://ausmalwiese.de/alphabet",
    "https://ausmalwiese.de/lernen",
    "https://ausmalwiese.de/figuren",
    "https://ausmalwiese.de/jahreszeiten",
    "https://ausmalwiese.de/essen-natur",
    "https://ausmalwiese.de/herbst",
    "https://ausmalwiese.de/halloween",
    "https://ausmalwiese.de/weihnachten",
    "https://ausmalwiese.de/winter",
    "https://ausmalwiese.de/advent",
    "https://ausmalwiese.de/sommer",
    "https://ausmalwiese.de/fruehling",
    "https://ausmalwiese.de/ostern",
    "https://ausmalwiese.de/blumen",
    "https://ausmalwiese.de/sport",
    "https://ausmalwiese.de/einhoerner",
    "https://ausmalwiese.de/dinosaurier",
    "https://ausmalwiese.de/bauernhof",
    "https://ausmalwiese.de/obst",
    "https://ausmalwiese.de/gemuese",
    "https://ausmalwiese.de/meerestiere",
    "https://ausmalwiese.de/weltraum",
    "https://ausmalwiese.de/zahlen-lernen",
    "https://ausmalwiese.de/wildtiere",
    "https://ausmalwiese.de/buchstaben",
    "https://ausmalwiese.de/sankt-martin",
    "https://ausmalwiese.de/menschen",
    "https://ausmalwiese.de/haustiere",
    "https://ausmalwiese.de/blockwelt",
    "https://ausmalwiese.de/berufe",
    "https://ausmalwiese.de/ausschneiden",
    "https://ausmalwiese.de/tanzen",
    "https://ausmalwiese.de/autos",
    "https://ausmalwiese.de/drachen",
            "https://ausmalwiese.de/baufahrzeuge",
    "https://ausmalwiese.de/deutschland",
    "https://ausmalwiese.de/babys",
    "https://ausmalwiese.de/maerchen",
    "https://ausmalwiese.de/wetter",
    "https://ausmalwiese.de/einsatzfahrzeuge",
    "https://ausmalwiese.de/verkehrsmittel",
    "https://ausmalwiese.de/nikolaus",
    "https://ausmalwiese.de/kuchen-suesses",
    "https://ausmalwiese.de/lesen",
    "https://ausmalwiese.de/schulanfang",
    "https://ausmalwiese.de/kalender.html",
]
CHANGED = {de: en for de, en in EN_PATHS.items() if de != en}
SLUG = re.compile(r"^/[a-z0-9]+(?:-[a-z0-9]+)*(?:/[a-z0-9]+(?:-[a-z0-9]+)*)?(?:\.html)?$")


class EnSlugMappingTests(unittest.TestCase):
    def test_mapping_covers_every_public_route(self):
        for path in PAGES.values():
            if path in ("/detail.html", "/print.html"):
                continue  # system pages keep their name in both locales
            self.assertIn(path, EN_PATHS, path)
        for path in STATIC_PATHS:
            self.assertIn(path, EN_PATHS, path)
        for route in (*GENERATOR["CATEGORY_ROUTES"], *GENERATOR["PILOT_TOPIC_ROUTES"]):
            self.assertIn("/" + route, EN_PATHS, route)

    def test_targets_unique_and_wellformed(self):
        self.assertEqual(len(set(EN_PATHS.values())), len(EN_PATHS))
        for target in EN_PATHS.values():
            if target != "/":
                self.assertRegex(target, SLUG)

    def test_only_already_english_routes_stay_unchanged(self):
        unchanged = {de for de, en in EN_PATHS.items() if de == en}
        self.assertEqual(
            unchanged, {"/", "/alphabet", "/halloween", "/winter", "/advent"})

    def test_german_static_urls_do_not_move(self):
        urls = GENERATOR["STATIC_URLS"]
        self.assertEqual(list(urls[:len(DE_STATIC_URLS)]), DE_STATIC_URLS)
        self.assertEqual(len(urls), 2 * len(DE_STATIC_URLS))

    def test_english_pages_map_is_derived_from_the_table(self):
        for name, path in PAGES.items():
            self.assertEqual(EN_PAGES[name], "/en" + EN_PATHS.get(path, path), name)


class EnSlugNginxTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.nginx = (ROOT / "deploy/nginx.conf").read_text(encoding="utf-8")

    def test_legacy_redirect_map_covers_exactly_the_changed_routes(self):
        block = re.search(
            r"map \$uri \$en_legacy_redirect \{(.*?)\n    \}", self.nginx, re.S)
        self.assertIsNotNone(block)
        entries = dict(re.findall(
            r'"(/en/[^"]+)"\s+"(/en/[^"]+)";', block.group(1)))
        expected = {"/en" + de: "/en" + en for de, en in CHANGED.items()}
        self.assertEqual(entries, expected)

    def test_legacy_location_matches_the_map_keys(self):
        match = re.search(
            r"location ~ \^/en/\(([^)]*)\)\$ \{\s*absolute_redirect off;\s*return 301 \$en_legacy_redirect;",
            self.nginx)
        self.assertIsNotNone(match)
        group = {part.replace("\\", "") for part in match.group(1).split("|")}
        expected = {de.lstrip("/") for de in CHANGED}
        self.assertEqual(group, expected)

    def test_clean_url_location_serves_the_english_slugs(self):
        groups = [g.split("|") for g in
                  re.findall(r"\^/en/\(([^)]*)\)\$", self.nginx)]
        serving = [g for g in groups if "jobs" in g]
        self.assertEqual(len(serving), 1)
        expected = {EN_PATHS["/" + r].lstrip("/")
                    for r in (*GENERATOR["CATEGORY_ROUTES"],
                              *GENERATOR["PILOT_TOPIC_ROUTES"])}
        expected.add("preschool")
        self.assertEqual(set(serving[0]), expected)


class EnSlugBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root = Path(tmp.name)
        for name in PAGES:
            shutil.copy(ROOT / (name + ".html"), cls.root)
        shutil.copytree(ROOT / "js", cls.root / "js")
        build(cls.root)

    def test_english_files_live_at_english_paths(self):
        en = self.root / "en"
        self.assertTrue((en / "jobs.html").is_file())
        self.assertTrue((en / "animals.html").is_file())
        self.assertTrue((en / "preschool" / "autumn.html").is_file())
        self.assertTrue((en / "calendar.html").is_file())
        self.assertTrue((en / "legal-notice.html").is_file())
        for old in ("berufe.html", "tiere.html", "kita.html", "kita-herbst.html",
                    "kalender.html", "impressum.html", "datenschutz.html"):
            self.assertFalse((en / old).exists(), old)
        # German files keep their names.
        self.assertTrue((self.root / "berufe.html").is_file())
        self.assertTrue((self.root / "kita-herbst.html").is_file())

    def test_pairs_point_at_each_other(self):
        de = (self.root / "berufe.html").read_text(encoding="utf-8")
        en = (self.root / "en" / "jobs.html").read_text(encoding="utf-8")
        self.assertIn(f'hreflang="en" href="{ORIGIN}/en/jobs"', de)
        self.assertIn(f'href="{ORIGIN}/en/jobs"', en)  # canonical
        self.assertIn('data-language-link lang="de" hreflang="de" href="/berufe"', en)
        js = (self.root / "en" / "js" / "topic-landing.js").read_text(encoding="utf-8")
        self.assertIn('berufe: "/en/jobs"', js)


if __name__ == "__main__":
    unittest.main()
