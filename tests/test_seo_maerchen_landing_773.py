"""Offline contract for the dedicated /maerchen topic landing page (#773)."""

import json
import re
import shutil
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://ausmalwiese.de"
SEED_IDS = ("4536153", "7724366", "1589637", "2122674", "7430396", "7924201")
DESCRIPTION = ("Kostenlose Märchen-Ausmalbilder für Kinder: Froschkönig "
               "mit Krone, Gartenzwerg, Hofnarr mit Eule, Rattenfänger und "
               "Märchenschloss entdecken und direkt auf A4 ausdrucken.")
INTRO = ("Märchen-Ausmalbilder für Kinder: Entdecke den Froschkönig mit "
         "Krone, einen Gartenzwerg und den Hofnarr mit Eule. Dazu kommen "
         "der Rattenfänger, ein weiterer Gartenzwerg und ein "
         "Märchenschloss. Wähle ein Motiv aus und drucke es kostenlos "
         "auf A4 aus.")


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class MaerchenLandingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = read("maerchen.html")
        cls.herbst = read("herbst.html")

    def initial_gallery(self):
        match = re.search(
            r"<div class=\"gallery\" data-topic-gallery aria-live=\"polite\">(.*?)</div>",
            self.page, re.S)
        self.assertIsNotNone(match)
        return match.group(1)

    def test_unique_metadata_and_exact_self_canonical(self):
        self.assertIn(
            "<title>Kostenlose Märchen-Ausmalbilder zum Ausdrucken | Ausmalwiese</title>",
            self.page)
        self.assertEqual(
            self.page.count(f"<link rel=\"canonical\" href=\"{ORIGIN}/maerchen\">"), 1)
        self.assertIn(
            "<h1 id=\"category-title\">Kostenlose Märchen-Ausmalbilder zum Ausdrucken</h1>",
            self.page)
        self.assertIn(f"<meta name=\"description\" content=\"{DESCRIPTION}\">", self.page)
        self.assertIn(f"<meta property=\"og:description\" content=\"{DESCRIPTION}\">", self.page)
        self.assertIn(f"<meta property=\"og:url\" content=\"{ORIGIN}/maerchen\">", self.page)
        self.assertIn(
            f"<meta property=\"og:image\" content=\"{ORIGIN}/assets/maerchen-topic-hero.webp\">",
            self.page)
        self.assertNotIn("content=\"noindex\"", self.page)
        self.assertIn("data-topic-page=\"maerchen\"", self.page)

    def test_unique_copy_is_not_herbst_text_with_swapped_noun(self):
        self.assertIn(INTRO, self.page)
        self.assertIn("Zauberhafte Motive aus der Märchenwelt", self.page)
        self.assertIn("Märchen entführen Kinder in eine Welt voller Wunder", self.page)
        herbst_intro = re.search(
            r"<div class=\"category-hero-copy[^\"]*\">.*?<p>(.*?)</p>",
            self.herbst, re.S).group(1)
        self.assertNotEqual(INTRO, herbst_intro)
        self.assertNotIn("gemütliche Herbsttage", self.page)
        self.assertNotIn("buntes Laub", self.page)

    def test_breadcrumb_json_ld_matches_visible_breadcrumb(self):
        match = re.search(
            r"<script type=\"application/ld\+json\">\s*(\{.*?\})\s*</script>",
            self.page, re.S)
        self.assertIsNotNone(match)
        data = json.loads(match.group(1))
        self.assertEqual(data["@type"], "BreadcrumbList")
        items = data["itemListElement"]
        self.assertEqual([item["position"] for item in items], [1, 2, 3])
        self.assertEqual(
            [(item["name"], item["item"]) for item in items],
            [("Startseite", f"{ORIGIN}/"),
             ("Figuren & Helden", f"{ORIGIN}/figuren"),
             ("Märchen", f"{ORIGIN}/maerchen")])
        self.assertIn(
            "<ol><li><a href=\"/\">Startseite</a></li>"
            "<li><a href=\"/figuren\">Figuren &amp; Helden</a></li>"
            "<li><span aria-current=\"page\">Märchen</span></li></ol>",
            self.page)

    def test_six_static_seed_cards_are_real_crawlable_html(self):
        cards = re.findall(
            r"<article class=\"coloring-card\">(.*?)</article>",
            self.initial_gallery(), re.S)
        self.assertEqual(len(cards), 6)
        found = []
        for card in cards:
            links = re.findall(r"href=\"/detail[.]html[?]id=([0-9]{7})\"", card)
            self.assertEqual(len(links), 2)
            self.assertEqual(links[0], links[1])
            image = re.search(
                r"<img[^>]+src=\"/media/([0-9]{7})/thumb[.]webp\"[^>]+alt=\"([^\"]+)\"",
                card)
            self.assertIsNotNone(image)
            self.assertEqual(image.group(1), links[0])
            self.assertGreaterEqual(len(image.group(2)), 12)
            found.append(links[0])
        self.assertEqual(tuple(found), SEED_IDS)
        self.assertEqual(len(set(found)), 6)

    def test_routing_and_internal_links_point_only_to_canonical_route(self):
        self.assertIn("maerchen: \"/maerchen\"", read("js/category-topic-discovery.js"))
        for script in ("js/app.js", "js/topic-landing.js"):
            source = read(script)
            self.assertIn("maerchen: \"/maerchen\"", source)
            self.assertIn("TOPIC_LANDING_ROUTES", source)
        index = read("index.html")
        self.assertIn("data-static-topic=\"maerchen\"", index)
        self.assertIn("href=\"/maerchen\"", index)
        for page in (index, self.page):
            self.assertNotIn("topic=maerchen", page)
            self.assertNotIn("?topic=maerchen", page)

    def test_container_and_clean_route_include_maerchen(self):
        self.assertIn("maerchen.html", read("Dockerfile"))
        nginx = read("deploy/nginx.conf")
        self.assertIn("deutschland|babys|maerchen", nginx)
        self.assertEqual(nginx.count("deutschland|babys|maerchen"), 2)
        self.assertIn("germany|babies|fairy-tales", nginx)
        self.assertIn("\"/en/maerchen\" \"/en/fairy-tales\";", nginx)

    def test_sitemap_includes_maerchen_once_per_locale(self):
        root = ET.fromstring(read("sitemap.xml"))
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls = [loc.text for loc in root.findall("sm:url/sm:loc", ns)]
        self.assertEqual(urls.count(f"{ORIGIN}/maerchen"), 1)
        self.assertEqual(urls.count(f"{ORIGIN}/en/fairy-tales"), 1)
        self.assertEqual(
            urls.index(f"{ORIGIN}/maerchen"), urls.index(f"{ORIGIN}/babys") + 1)
        self.assertEqual(
            urls.index(f"{ORIGIN}/en/fairy-tales"),
            urls.index(f"{ORIGIN}/en/babies") + 1)


class MaerchenEnglishBuildTests(unittest.TestCase):
    """Build the real DE/EN pair and pin hreflang + full EN localisation."""

    @classmethod
    def setUpClass(cls):
        import sys
        sys.path.insert(0, str(ROOT / "tools"))
        from build_english import PAGES, build
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root = Path(tmp.name)
        for name in PAGES:
            shutil.copy(ROOT / (name + ".html"), cls.root)
        shutil.copytree(ROOT / "js", cls.root / "js")
        build(cls.root)
        cls.de = (cls.root / "maerchen.html").read_text(encoding="utf-8")
        cls.en = (cls.root / "en" / "fairy-tales.html").read_text(encoding="utf-8")

    def alternates(self, page):
        return re.findall(r"<link rel=\"alternate\" hreflang=\"([^\"]+)\" href=\"([^\"]+)\">", page)

    def test_hreflang_set_is_identical_and_reciprocal_in_both_locales(self):
        expected = [("de", f"{ORIGIN}/maerchen"),
                    ("en", f"{ORIGIN}/en/fairy-tales"),
                    ("x-default", f"{ORIGIN}/maerchen")]
        self.assertEqual(self.alternates(self.de), expected)
        self.assertEqual(self.alternates(self.en), expected)

    def test_english_page_is_fully_localised(self):
        self.assertIn("<html lang=\"en\">", self.en)
        self.assertIn(
            "<title>Free printable fairy tale coloring pages | Ausmalwiese</title>",
            self.en)
        self.assertIn(
            f"<link rel=\"canonical\" href=\"{ORIGIN}/en/fairy-tales\">", self.en)
        self.assertIn(
            "<h1 id=\"category-title\">Free printable fairy tale coloring pages</h1>",
            self.en)
        self.assertIn("Fairy tale coloring pages for kids: Discover the Frog Prince with Crown",
                      self.en)
        self.assertIn("Magical designs from the world of fairy tales", self.en)
        self.assertIn("Fairy tales whisk children away to a world full of wonder", self.en)
        self.assertNotRegex(
            self.en, r"Malvorlagen|Drucken|Datenschutz|Startseite|Ausmalbilder|Vorschule")

    def test_english_json_ld_points_at_english_urls(self):
        match = re.search(
            r"<script type=\"application/ld\+json\">\s*(\{.*?\})\s*</script>",
            self.en, re.S)
        self.assertIsNotNone(match)
        data = json.loads(match.group(1))
        items = data["itemListElement"]
        self.assertEqual(
            [(item["name"], item["item"]) for item in items],
            [("Home", f"{ORIGIN}/en/"),
             ("Characters & heroes", f"{ORIGIN}/en/characters"),
             ("Fairy tales", f"{ORIGIN}/en/fairy-tales")])


if __name__ == "__main__":
    unittest.main()
