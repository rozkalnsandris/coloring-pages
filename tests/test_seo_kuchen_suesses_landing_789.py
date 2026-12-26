"""Offline contract for the dedicated /kuchen-suesses topic landing page (#789)."""

import json
import re
import shutil
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://ausmalwiese.de"
SEED_IDS = ("1334364", "9961726", "6888076", "4984739", "4209902")
DESCRIPTION = ("Kostenlose Kuchen &amp; Süßes-Ausmalbilder für Kinder: Donut, Cupcake, Kuchen und Kekse entdecken und direkt auf A4 ausdrucken.")
INTRO = ("Kuchen &amp; Süßes-Ausmalbilder für Kinder: Entdecke einen Donut mit Streuseln, einen Cupcake mit Kirsche, einen Kuchen mit Kirsche, einen Minecraft-Kuchen und zwei Kinder, die Kekse backen. Wähle ein Motiv aus und drucke es kostenlos auf A4 aus.")


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class KuchenSuessesLandingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = read("kuchen-suesses.html")
        cls.obst = read("obst.html")

    def initial_gallery(self):
        match = re.search(
            r"<div class=\"gallery\" data-topic-gallery aria-live=\"polite\">(.*?)</div>",
            self.page, re.S)
        self.assertIsNotNone(match)
        return match.group(1)

    def test_unique_metadata_and_exact_self_canonical(self):
        self.assertIn(
            "<title>Kostenlose Kuchen &amp; Süßes-Ausmalbilder zum Ausdrucken | Ausmalwiese</title>",
            self.page)
        self.assertEqual(
            self.page.count(f"<link rel=\"canonical\" href=\"{ORIGIN}/kuchen-suesses\">"), 1)
        self.assertIn(
            "<h1 id=\"category-title\">Kostenlose Kuchen &amp; Süßes-Ausmalbilder zum Ausdrucken</h1>",
            self.page)
        self.assertIn(f"<meta name=\"description\" content=\"{DESCRIPTION}\">", self.page)
        self.assertIn(f"<meta property=\"og:description\" content=\"{DESCRIPTION}\">", self.page)
        self.assertIn(f"<meta property=\"og:url\" content=\"{ORIGIN}/kuchen-suesses\">", self.page)
        self.assertIn(
            f"<meta property=\"og:image\" content=\"{ORIGIN}/assets/kuchen-suesses-topic-hero.webp\">",
            self.page)
        self.assertNotIn("content=\"noindex\"", self.page)
        self.assertIn("data-topic-page=\"kuchen-suesses\"", self.page)

    def test_unique_copy_is_not_obst_text_with_swapped_noun(self):
        self.assertIn(INTRO, self.page)
        self.assertIn("Süße Motive, die Appetit aufs Ausmalen machen", self.page)
        self.assertIn("Ob Geburtstagskuchen, Cupcake oder Donut", self.page)
        sibling_intro = re.search(
            r"<div class=\"category-hero-copy[^\"]*\">.*?<p>(.*?)</p>",
            self.obst, re.S).group(1)
        self.assertNotEqual(INTRO, sibling_intro)
        self.assertNotIn("Nikolaus", self.page)
        self.assertNotIn("Weihnachtsmann", self.page)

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
             ("Essen & Natur", f"{ORIGIN}/essen-natur"),
             ("Kuchen & Süßes", f"{ORIGIN}/kuchen-suesses")])
        self.assertIn(
            "<ol><li><a href=\"/\">Startseite</a></li>"
            "<li><a href=\"/essen-natur\">Essen &amp; Natur</a></li>"
            "<li><span aria-current=\"page\">Kuchen &amp; Süßes</span></li></ol>",
            self.page)

    def test_five_static_seed_cards_are_real_crawlable_html(self):
        cards = re.findall(
            r"<article class=\"coloring-card\">(.*?)</article>",
            self.initial_gallery(), re.S)
        self.assertEqual(len(cards), 5)
        found = []
        for card in cards:
            links = re.findall(r"href=\"/detail[.]html[?]id=([0-9a-z][0-9a-z-]*)\"", card)
            self.assertEqual(len(links), 2)
            self.assertEqual(links[0], links[1])
            image = re.search(
                r"<img[^>]+src=\"/media/([0-9a-z][0-9a-z-]*)/thumb[.]webp\"[^>]+alt=\"([^\"]+)\"",
                card)
            self.assertIsNotNone(image)
            self.assertEqual(image.group(1), links[0])
            self.assertGreaterEqual(len(image.group(2)), 12)
            found.append(links[0])
        self.assertEqual(tuple(found), SEED_IDS)
        self.assertEqual(len(set(found)), 5)

    def test_routing_and_internal_links_point_only_to_canonical_route(self):
        self.assertIn("\"kuchen-suesses\": \"/kuchen-suesses\"", read("js/category-topic-discovery.js"))
        for script in ("js/app.js", "js/topic-landing.js"):
            source = read(script)
            self.assertIn("\"kuchen-suesses\": \"/kuchen-suesses\"", source)
            self.assertIn("TOPIC_LANDING_ROUTES", source)
        index = read("index.html")
        self.assertIn("data-static-topic=\"kuchen-suesses\"", index)
        self.assertIn("href=\"/kuchen-suesses\"", index)
        for page in (index, self.page):
            self.assertNotIn("topic=kuchen-suesses", page)
            self.assertNotIn("?topic=kuchen-suesses", page)

    def test_container_and_clean_route_include_kuchen_suesses(self):
        self.assertIn("kuchen-suesses.html", read("Dockerfile"))
        nginx = read("deploy/nginx.conf")
        self.assertIn("verkehrsmittel|nikolaus|kuchen-suesses", nginx)
        self.assertEqual(nginx.count("verkehrsmittel|nikolaus|kuchen-suesses"), 2)
        self.assertIn("st-nicholas-day|cakes-and-sweets", nginx)
        self.assertIn("\"/en/kuchen-suesses\" \"/en/cakes-and-sweets\";", nginx)

    def test_sitemap_includes_kuchen_suesses_once_per_locale(self):
        root = ET.fromstring(read("sitemap.xml"))
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls = [loc.text for loc in root.findall("sm:url/sm:loc", ns)]
        self.assertEqual(urls.count(f"{ORIGIN}/kuchen-suesses"), 1)
        self.assertEqual(urls.count(f"{ORIGIN}/en/cakes-and-sweets"), 1)
        self.assertEqual(
            urls.index(f"{ORIGIN}/kuchen-suesses"), urls.index(f"{ORIGIN}/nikolaus") + 1)
        self.assertEqual(
            urls.index(f"{ORIGIN}/en/cakes-and-sweets"),
            urls.index(f"{ORIGIN}/en/st-nicholas-day") + 1)


class KuchenSuessesEnglishBuildTests(unittest.TestCase):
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
        cls.de = (cls.root / "kuchen-suesses.html").read_text(encoding="utf-8")
        cls.en = (cls.root / "en" / "cakes-and-sweets.html").read_text(encoding="utf-8")

    def alternates(self, page):
        return re.findall(r"<link rel=\"alternate\" hreflang=\"([^\"]+)\" href=\"([^\"]+)\">", page)

    def test_hreflang_set_is_identical_and_reciprocal_in_both_locales(self):
        expected = [("de", f"{ORIGIN}/kuchen-suesses"),
                    ("en", f"{ORIGIN}/en/cakes-and-sweets"),
                    ("x-default", f"{ORIGIN}/kuchen-suesses")]
        self.assertEqual(self.alternates(self.de), expected)
        self.assertEqual(self.alternates(self.en), expected)

    def test_english_page_is_fully_localised(self):
        self.assertIn("<html lang=\"en\">", self.en)
        self.assertIn(
            "<title>Free printable cakes &amp; sweets coloring pages | Ausmalwiese</title>",
            self.en)
        self.assertIn(
            f"<link rel=\"canonical\" href=\"{ORIGIN}/en/cakes-and-sweets\">", self.en)
        self.assertIn(
            "<h1 id=\"category-title\">Free printable cakes &amp; sweets coloring pages</h1>",
            self.en)
        self.assertIn("Cakes &amp; sweets coloring pages for kids: Discover a donut with sprinkles, a cupcake with a cherry, a cake with a cherry, a Minecraft cake",
                      self.en)
        self.assertIn("Sweet designs that make you want to start coloring", self.en)
        self.assertIn("Whether birthday cake, cupcake or donut", self.en)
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
             ("Food & nature", f"{ORIGIN}/en/food-and-nature"),
             ("Cakes & sweets", f"{ORIGIN}/en/cakes-and-sweets")])


if __name__ == "__main__":
    unittest.main()
