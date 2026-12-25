"""Offline contract for the dedicated /ausschneiden topic landing page (#749)."""

import json
import re
import shutil
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://ausmalwiese.de"
SEED_IDS = ("9876845", "3433777", "8650289", "5993250", "7736163", "2882582")
DESCRIPTION = ("Kostenlose Ausschneiden-Ausmalbilder für Kinder: Eulen, "
               "Schneemann, Monster, Pilz und Kürbisfigur zum Ausschneiden, "
               "Kleben und Zusammensetzen entdecken und direkt auf A4 ausdrucken.")
INTRO = ("Ausschneiden-Ausmalbilder für Kinder: Entdecke die Eulen zum "
         "Ausschneiden und Kleben, den Schneemann und das Monster zum "
         "Zusammensetzen und den Pilz, die Eichel und die Kürbisfigur zum "
         "Ausschneiden und Zusammenbauen. Dazu kommen Wintertiere und ein "
         "Vogelscheuchen-Bär zum Ausschneiden. Wähle ein Motiv aus und "
         "drucke es kostenlos auf A4 aus.")


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class AusschneidenLandingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = read("ausschneiden.html")
        cls.herbst = read("herbst.html")

    def initial_gallery(self):
        match = re.search(
            r"<div class=\"gallery\" data-topic-gallery aria-live=\"polite\">(.*?)</div>",
            self.page, re.S)
        self.assertIsNotNone(match)
        return match.group(1)

    def test_unique_metadata_and_exact_self_canonical(self):
        self.assertIn(
            "<title>Kostenlose Ausschneiden-Ausmalbilder zum Ausdrucken | Ausmalwiese</title>",
            self.page)
        self.assertEqual(
            self.page.count(f"<link rel=\"canonical\" href=\"{ORIGIN}/ausschneiden\">"), 1)
        self.assertIn(
            "<h1 id=\"category-title\">Kostenlose Ausschneiden-Ausmalbilder zum Ausdrucken</h1>",
            self.page)
        self.assertIn(f"<meta name=\"description\" content=\"{DESCRIPTION}\">", self.page)
        self.assertIn(f"<meta property=\"og:description\" content=\"{DESCRIPTION}\">", self.page)
        self.assertIn(f"<meta property=\"og:url\" content=\"{ORIGIN}/ausschneiden\">", self.page)
        self.assertIn(
            f"<meta property=\"og:image\" content=\"{ORIGIN}/assets/ausschneiden-topic-hero.webp\">",
            self.page)
        self.assertNotIn("content=\"noindex\"", self.page)
        self.assertIn("data-topic-page=\"ausschneiden\"", self.page)

    def test_unique_copy_is_not_herbst_text_with_swapped_noun(self):
        self.assertIn(INTRO, self.page)
        self.assertIn("Von der Eule bis zum Schneemann: Ausschneiden, Kleben und Zusammensetzen", self.page)
        self.assertIn("entlang der Linien aus", self.page)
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
             ("Lernen", f"{ORIGIN}/lernen"),
             ("Ausschneiden", f"{ORIGIN}/ausschneiden")])
        self.assertIn(
            "<ol><li><a href=\"/\">Startseite</a></li>"
            "<li><a href=\"/lernen\">Lernen</a></li>"
            "<li><span aria-current=\"page\">Ausschneiden</span></li></ol>",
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
        self.assertIn("ausschneiden: \"/ausschneiden\"", read("js/category-topic-discovery.js"))
        for script in ("js/app.js", "js/topic-landing.js"):
            source = read(script)
            self.assertIn("ausschneiden: \"/ausschneiden\"", source)
            self.assertIn("TOPIC_LANDING_ROUTES", source)
        index = read("index.html")
        self.assertIn("data-static-topic=\"ausschneiden\"", index)
        self.assertIn("href=\"/ausschneiden\"", index)
        for page in (index, self.page):
            self.assertNotIn("topic=ausschneiden", page)
            self.assertNotIn("?topic=ausschneiden", page)

    def test_container_and_clean_route_include_ausschneiden(self):
        self.assertIn("ausschneiden.html", read("Dockerfile"))
        nginx = read("deploy/nginx.conf")
        self.assertIn("haustiere|blockwelt|berufe|ausschneiden", nginx)
        self.assertEqual(nginx.count("haustiere|blockwelt|berufe|ausschneiden"), 2)

    def test_sitemap_includes_ausschneiden_once_per_locale(self):
        root = ET.fromstring(read("sitemap.xml"))
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls = [loc.text for loc in root.findall("sm:url/sm:loc", ns)]
        self.assertEqual(urls.count(f"{ORIGIN}/ausschneiden"), 1)
        self.assertEqual(urls.count(f"{ORIGIN}/en/ausschneiden"), 1)
        self.assertEqual(
            urls.index(f"{ORIGIN}/ausschneiden"), urls.index(f"{ORIGIN}/berufe") + 1)
        self.assertEqual(
            urls.index(f"{ORIGIN}/en/ausschneiden"),
            urls.index(f"{ORIGIN}/en/berufe") + 1)


class AusschneidenEnglishBuildTests(unittest.TestCase):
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
        cls.de = (cls.root / "ausschneiden.html").read_text(encoding="utf-8")
        cls.en = (cls.root / "en" / "ausschneiden.html").read_text(encoding="utf-8")

    def alternates(self, page):
        return re.findall(r"<link rel=\"alternate\" hreflang=\"([^\"]+)\" href=\"([^\"]+)\">", page)

    def test_hreflang_set_is_identical_and_reciprocal_in_both_locales(self):
        expected = [("de", f"{ORIGIN}/ausschneiden"),
                    ("en", f"{ORIGIN}/en/ausschneiden"),
                    ("x-default", f"{ORIGIN}/ausschneiden")]
        self.assertEqual(self.alternates(self.de), expected)
        self.assertEqual(self.alternates(self.en), expected)

    def test_english_page_is_fully_localised(self):
        self.assertIn("<html lang=\"en\">", self.en)
        self.assertIn(
            "<title>Free printable cut-out coloring pages | Ausmalwiese</title>",
            self.en)
        self.assertIn(
            f"<link rel=\"canonical\" href=\"{ORIGIN}/en/ausschneiden\">", self.en)
        self.assertIn(
            "<h1 id=\"category-title\">Free printable cut-out coloring pages</h1>",
            self.en)
        self.assertIn("Cutting out coloring pages for kids: Discover the owls to cut out",
                      self.en)
        self.assertIn("From the owl to the snowman: cutting out, gluing and assembling", self.en)
        self.assertIn("Cutting takes practice: With these templates, children cut out", self.en)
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
             ("Learning", f"{ORIGIN}/en/lernen"),
             ("Cutting Out", f"{ORIGIN}/en/ausschneiden")])


if __name__ == "__main__":
    unittest.main()
