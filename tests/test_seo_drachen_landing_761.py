"""Offline contract for the dedicated /drachen topic landing page (#761)."""

import json
import re
import shutil
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://ausmalwiese.de"
SEED_IDS = ("6623881", "9137410", "7346128", "6320878", "6818106", "8266814")
DESCRIPTION = ("Kostenlose Drachen-Ausmalbilder für Kinder: Drachenbaby, "
               "Feuerdrache, Drachenfamilie und weitere freundliche "
               "Drachen entdecken und direkt auf A4 ausdrucken.")
INTRO = ("Drachen-Ausmalbilder für Kinder: Entdecke den freundlichen "
         "Drachen, das Drachenbaby mit Stern und das winkende "
         "Drachenbaby. Dazu kommen ein kleiner Drache mit Flamme, ein "
         "schlafendes Drachenbaby und ein Drachenbaby, das gerade aus "
         "dem Ei schlüpft. Auch die Drachenfamilie, ein sitzender "
         "kleiner Drache und ein kleiner Feuerdrache warten aufs "
         "Ausmalen. Wähle ein Motiv aus und drucke es kostenlos auf A4 aus.")


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class DrachenLandingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = read("drachen.html")
        cls.herbst = read("herbst.html")

    def initial_gallery(self):
        match = re.search(
            r"<div class=\"gallery\" data-topic-gallery aria-live=\"polite\">(.*?)</div>",
            self.page, re.S)
        self.assertIsNotNone(match)
        return match.group(1)

    def test_unique_metadata_and_exact_self_canonical(self):
        self.assertIn(
            "<title>Kostenlose Drachen-Ausmalbilder zum Ausdrucken | Ausmalwiese</title>",
            self.page)
        self.assertEqual(
            self.page.count(f"<link rel=\"canonical\" href=\"{ORIGIN}/drachen\">"), 1)
        self.assertIn(
            "<h1 id=\"category-title\">Kostenlose Drachen-Ausmalbilder zum Ausdrucken</h1>",
            self.page)
        self.assertIn(f"<meta name=\"description\" content=\"{DESCRIPTION}\">", self.page)
        self.assertIn(f"<meta property=\"og:description\" content=\"{DESCRIPTION}\">", self.page)
        self.assertIn(f"<meta property=\"og:url\" content=\"{ORIGIN}/drachen\">", self.page)
        self.assertIn(
            f"<meta property=\"og:image\" content=\"{ORIGIN}/assets/drachen-topic-hero.webp\">",
            self.page)
        self.assertNotIn("content=\"noindex\"", self.page)
        self.assertIn("data-topic-page=\"drachen\"", self.page)

    def test_unique_copy_is_not_herbst_text_with_swapped_noun(self):
        self.assertIn(INTRO, self.page)
        self.assertIn("Kleine Drachen, große Abenteuer", self.page)
        self.assertIn("Feuer spucken sie nur ein bisschen", self.page)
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
             ("Drachen", f"{ORIGIN}/drachen")])
        self.assertIn(
            "<ol><li><a href=\"/\">Startseite</a></li>"
            "<li><a href=\"/figuren\">Figuren &amp; Helden</a></li>"
            "<li><span aria-current=\"page\">Drachen</span></li></ol>",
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
        self.assertIn("drachen: \"/drachen\"", read("js/category-topic-discovery.js"))
        for script in ("js/app.js", "js/topic-landing.js"):
            source = read(script)
            self.assertIn("drachen: \"/drachen\"", source)
            self.assertIn("TOPIC_LANDING_ROUTES", source)
        index = read("index.html")
        self.assertIn("data-static-topic=\"drachen\"", index)
        self.assertIn("href=\"/drachen\"", index)
        for page in (index, self.page):
            self.assertNotIn("topic=drachen", page)
            self.assertNotIn("?topic=drachen", page)

    def test_container_and_clean_route_include_drachen(self):
        self.assertIn("drachen.html", read("Dockerfile"))
        nginx = read("deploy/nginx.conf")
        self.assertIn("tanzen|autos|drachen", nginx)
        self.assertEqual(nginx.count("tanzen|autos|drachen"), 2)
        self.assertIn("dancing|cars|dragons", nginx)
        self.assertIn("\"/en/drachen\" \"/en/dragons\";", nginx)

    def test_sitemap_includes_drachen_once_per_locale(self):
        root = ET.fromstring(read("sitemap.xml"))
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls = [loc.text for loc in root.findall("sm:url/sm:loc", ns)]
        self.assertEqual(urls.count(f"{ORIGIN}/drachen"), 1)
        self.assertEqual(urls.count(f"{ORIGIN}/en/dragons"), 1)
        self.assertEqual(
            urls.index(f"{ORIGIN}/drachen"), urls.index(f"{ORIGIN}/autos") + 1)
        self.assertEqual(
            urls.index(f"{ORIGIN}/en/dragons"),
            urls.index(f"{ORIGIN}/en/cars") + 1)


class DrachenEnglishBuildTests(unittest.TestCase):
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
        cls.de = (cls.root / "drachen.html").read_text(encoding="utf-8")
        cls.en = (cls.root / "en" / "dragons.html").read_text(encoding="utf-8")

    def alternates(self, page):
        return re.findall(r"<link rel=\"alternate\" hreflang=\"([^\"]+)\" href=\"([^\"]+)\">", page)

    def test_hreflang_set_is_identical_and_reciprocal_in_both_locales(self):
        expected = [("de", f"{ORIGIN}/drachen"),
                    ("en", f"{ORIGIN}/en/dragons"),
                    ("x-default", f"{ORIGIN}/drachen")]
        self.assertEqual(self.alternates(self.de), expected)
        self.assertEqual(self.alternates(self.en), expected)

    def test_english_page_is_fully_localised(self):
        self.assertIn("<html lang=\"en\">", self.en)
        self.assertIn(
            "<title>Free printable dragon coloring pages | Ausmalwiese</title>",
            self.en)
        self.assertIn(
            f"<link rel=\"canonical\" href=\"{ORIGIN}/en/dragons\">", self.en)
        self.assertIn(
            "<h1 id=\"category-title\">Free printable dragon coloring pages</h1>",
            self.en)
        self.assertIn("Dragon coloring pages for kids: Discover the friendly dragon",
                      self.en)
        self.assertIn("Little dragons, big adventures", self.en)
        self.assertIn("They only breathe a little fire: The dragons in these templates are friendly, curious", self.en)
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
             ("Dragons", f"{ORIGIN}/en/dragons")])


if __name__ == "__main__":
    unittest.main()
