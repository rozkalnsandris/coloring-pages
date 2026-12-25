"""Offline contract for the dedicated /babys topic landing page (#770)."""

import json
import re
import shutil
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://ausmalwiese.de"
SEED_IDS = ("4172058", "3622601", "7384516", "0626407", "5712843", "9048462")
DESCRIPTION = ("Kostenlose Babys-Ausmalbilder für Kinder: Baby mit Teddy, "
               "Baby im Kinderwagen, Baby in der Badewanne, Baby mit "
               "Bausteinen und Baby mit Spielzeug entdecken und direkt "
               "auf A4 ausdrucken.")
INTRO = ("Babys-Ausmalbilder für Kinder: Entdecke ein Baby, das mit einem "
         "Ball krabbelt, ein Baby in der Badewanne und ein Baby im "
         "Hochstuhl. Dazu kommen ein Baby im Kinderwagen, ein Baby mit "
         "Bausteinen und ein Baby mit Teddy. Auch ein Baby mit Spielzeug "
         "wartet aufs Ausmalen. Wähle ein Motiv aus und drucke es "
         "kostenlos auf A4 aus.")


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class BabysLandingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = read("babys.html")
        cls.herbst = read("herbst.html")

    def initial_gallery(self):
        match = re.search(
            r"<div class=\"gallery\" data-topic-gallery aria-live=\"polite\">(.*?)</div>",
            self.page, re.S)
        self.assertIsNotNone(match)
        return match.group(1)

    def test_unique_metadata_and_exact_self_canonical(self):
        self.assertIn(
            "<title>Kostenlose Babys-Ausmalbilder zum Ausdrucken | Ausmalwiese</title>",
            self.page)
        self.assertEqual(
            self.page.count(f"<link rel=\"canonical\" href=\"{ORIGIN}/babys\">"), 1)
        self.assertIn(
            "<h1 id=\"category-title\">Kostenlose Babys-Ausmalbilder zum Ausdrucken</h1>",
            self.page)
        self.assertIn(f"<meta name=\"description\" content=\"{DESCRIPTION}\">", self.page)
        self.assertIn(f"<meta property=\"og:description\" content=\"{DESCRIPTION}\">", self.page)
        self.assertIn(f"<meta property=\"og:url\" content=\"{ORIGIN}/babys\">", self.page)
        self.assertIn(
            f"<meta property=\"og:image\" content=\"{ORIGIN}/assets/babys-topic-hero.webp\">",
            self.page)
        self.assertNotIn("content=\"noindex\"", self.page)
        self.assertIn("data-topic-page=\"babys\"", self.page)

    def test_unique_copy_is_not_herbst_text_with_swapped_noun(self):
        self.assertIn(INTRO, self.page)
        self.assertIn("Erste Malvorlagen für die Kleinsten", self.page)
        self.assertIn("Babys sind für kleine Kinder ein wunderbares Motiv", self.page)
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
             ("Babys", f"{ORIGIN}/babys")])
        self.assertIn(
            "<ol><li><a href=\"/\">Startseite</a></li>"
            "<li><a href=\"/figuren\">Figuren &amp; Helden</a></li>"
            "<li><span aria-current=\"page\">Babys</span></li></ol>",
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
        self.assertIn("babys: \"/babys\"", read("js/category-topic-discovery.js"))
        for script in ("js/app.js", "js/topic-landing.js"):
            source = read(script)
            self.assertIn("babys: \"/babys\"", source)
            self.assertIn("TOPIC_LANDING_ROUTES", source)
        index = read("index.html")
        self.assertIn("data-static-topic=\"babys\"", index)
        self.assertIn("href=\"/babys\"", index)
        for page in (index, self.page):
            self.assertNotIn("topic=babys", page)
            self.assertNotIn("?topic=babys", page)

    def test_container_and_clean_route_include_babys(self):
        self.assertIn("babys.html", read("Dockerfile"))
        nginx = read("deploy/nginx.conf")
        self.assertIn("drachen|baufahrzeuge|deutschland|babys", nginx)
        self.assertEqual(nginx.count("drachen|baufahrzeuge|deutschland|babys"), 2)
        self.assertIn("dragons|construction-vehicles|germany|babies", nginx)
        self.assertIn("\"/en/babys\" \"/en/babies\";", nginx)

    def test_sitemap_includes_babys_once_per_locale(self):
        root = ET.fromstring(read("sitemap.xml"))
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls = [loc.text for loc in root.findall("sm:url/sm:loc", ns)]
        self.assertEqual(urls.count(f"{ORIGIN}/babys"), 1)
        self.assertEqual(urls.count(f"{ORIGIN}/en/babies"), 1)
        self.assertEqual(
            urls.index(f"{ORIGIN}/babys"), urls.index(f"{ORIGIN}/deutschland") + 1)
        self.assertEqual(
            urls.index(f"{ORIGIN}/en/babies"),
            urls.index(f"{ORIGIN}/en/germany") + 1)


class BabysEnglishBuildTests(unittest.TestCase):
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
        cls.de = (cls.root / "babys.html").read_text(encoding="utf-8")
        cls.en = (cls.root / "en" / "babies.html").read_text(encoding="utf-8")

    def alternates(self, page):
        return re.findall(r"<link rel=\"alternate\" hreflang=\"([^\"]+)\" href=\"([^\"]+)\">", page)

    def test_hreflang_set_is_identical_and_reciprocal_in_both_locales(self):
        expected = [("de", f"{ORIGIN}/babys"),
                    ("en", f"{ORIGIN}/en/babies"),
                    ("x-default", f"{ORIGIN}/babys")]
        self.assertEqual(self.alternates(self.de), expected)
        self.assertEqual(self.alternates(self.en), expected)

    def test_english_page_is_fully_localised(self):
        self.assertIn("<html lang=\"en\">", self.en)
        self.assertIn(
            "<title>Free printable baby coloring pages | Ausmalwiese</title>",
            self.en)
        self.assertIn(
            f"<link rel=\"canonical\" href=\"{ORIGIN}/en/babies\">", self.en)
        self.assertIn(
            "<h1 id=\"category-title\">Free printable baby coloring pages</h1>",
            self.en)
        self.assertIn("Baby coloring pages for kids: Discover a baby crawling with a ball",
                      self.en)
        self.assertIn("First coloring pages for little ones", self.en)
        self.assertIn("Babies are a wonderful design for young children", self.en)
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
             ("Babies", f"{ORIGIN}/en/babies")])


if __name__ == "__main__":
    unittest.main()
