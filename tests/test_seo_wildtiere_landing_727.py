"""Offline contract for the dedicated /wildtiere topic landing page (#727)."""

import json
import re
import shutil
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://ausmalwiese.de"
SEED_IDS = ("7958657", "0839470", "9642164", "5812046", "6247318", "5710253")
DESCRIPTION = ("Kostenlose Wildtiere-Ausmalbilder für Kinder: Löwe, Tiger, "
               "Elefant, Giraffe und weitere wilde Tiere entdecken und direkt "
               "auf A4 ausdrucken.")
INTRO = ("Wildtiere-Ausmalbilder für Kinder: Entdecke Löwe, Tiger und Elefant, "
         "dazu Giraffe, Zebra und Nilpferd aus der Savanne, Eisbär und Pinguin "
         "aus Eis und Schnee und Fuchs, Bär und Eule aus unseren Wäldern. "
         "Jedes Tier wartet auf deine Farben – wähle ein Motiv aus, öffne die "
         "Vorschau und drucke die Malvorlage kostenlos auf A4 aus.")


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class WildtiereLandingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = read("wildtiere.html")
        cls.herbst = read("herbst.html")

    def initial_gallery(self):
        match = re.search(
            r'<div class="gallery" data-topic-gallery aria-live="polite">(.*?)</div>',
            self.page, re.S)
        self.assertIsNotNone(match)
        return match.group(1)

    def test_unique_metadata_and_exact_self_canonical(self):
        self.assertIn(
            "<title>Kostenlose Wildtiere-Ausmalbilder zum Ausdrucken | Ausmalwiese</title>",
            self.page)
        self.assertEqual(
            self.page.count(f'<link rel="canonical" href="{ORIGIN}/wildtiere">'), 1)
        self.assertIn(
            '<h1 id="category-title">Kostenlose Wildtiere-Ausmalbilder zum Ausdrucken</h1>',
            self.page)
        self.assertIn(f'<meta name="description" content="{DESCRIPTION}">', self.page)
        self.assertIn(f'<meta property="og:description" content="{DESCRIPTION}">', self.page)
        self.assertIn(f'<meta property="og:url" content="{ORIGIN}/wildtiere">', self.page)
        self.assertIn(
            f'<meta property="og:image" content="{ORIGIN}/assets/wildtiere-topic-hero.webp">',
            self.page)
        self.assertNotIn('content="noindex"', self.page)
        self.assertIn('data-topic-page="wildtiere"', self.page)

    def test_unique_copy_is_not_herbst_text_with_swapped_noun(self):
        self.assertIn(INTRO, self.page)
        self.assertIn("Vom Wald bis zur Savanne: wilde Tiere ausmalen", self.page)
        self.assertIn("Ein Zebra kann auch Regenbogenstreifen tragen", self.page)
        herbst_intro = re.search(
            r'<div class="category-hero-copy[^"]*">.*?<p>(.*?)</p>',
            self.herbst, re.S).group(1)
        self.assertNotEqual(INTRO, herbst_intro)
        self.assertNotIn("gemütliche Herbsttage", self.page)
        self.assertNotIn("buntes Laub", self.page)

    def test_breadcrumb_json_ld_matches_visible_breadcrumb(self):
        match = re.search(
            r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>',
            self.page, re.S)
        self.assertIsNotNone(match)
        data = json.loads(match.group(1))
        self.assertEqual(data["@type"], "BreadcrumbList")
        items = data["itemListElement"]
        self.assertEqual([item["position"] for item in items], [1, 2, 3])
        self.assertEqual(
            [(item["name"], item["item"]) for item in items],
            [("Startseite", f"{ORIGIN}/"),
             ("Tiere", f"{ORIGIN}/tiere"),
             ("Wildtiere", f"{ORIGIN}/wildtiere")])
        self.assertIn(
            '<ol><li><a href="/">Startseite</a></li>'
            '<li><a href="/tiere">Tiere</a></li>'
            '<li><span aria-current="page">Wildtiere</span></li></ol>',
            self.page)

    def test_six_static_seed_cards_are_real_crawlable_html(self):
        cards = re.findall(
            r'<article class="coloring-card">(.*?)</article>',
            self.initial_gallery(), re.S)
        self.assertEqual(len(cards), 6)
        found = []
        for card in cards:
            links = re.findall(r'href="/detail[.]html[?]id=([0-9]{7})"', card)
            self.assertEqual(len(links), 2)
            self.assertEqual(links[0], links[1])
            image = re.search(
                r'<img[^>]+src="/media/([0-9]{7})/thumb[.]webp"[^>]+alt="([^"]+)"',
                card)
            self.assertIsNotNone(image)
            self.assertEqual(image.group(1), links[0])
            self.assertGreaterEqual(len(image.group(2)), 12)
            found.append(links[0])
        self.assertEqual(tuple(found), SEED_IDS)
        self.assertEqual(len(set(found)), 6)

    def test_routing_and_internal_links_point_only_to_canonical_route(self):
        self.assertIn('wildtiere: "/wildtiere"', read("js/category-topic-discovery.js"))
        for script in ("js/app.js", "js/topic-landing.js"):
            source = read(script)
            self.assertIn('wildtiere: "/wildtiere"', source)
            self.assertIn("TOPIC_LANDING_ROUTES", source)
        index = read("index.html")
        self.assertIn('data-static-topic="wildtiere"', index)
        self.assertIn('href="/wildtiere"', index)
        for page in (index, self.page):
            self.assertNotIn("topic=wildtiere", page)
            self.assertNotIn("?topic=wildtiere", page)

    def test_container_and_clean_route_include_wildtiere(self):
        self.assertIn("wildtiere.html", read("Dockerfile"))
        nginx = read("deploy/nginx.conf")
        self.assertIn("zahlen-lernen|wildtiere", nginx)
        self.assertEqual(nginx.count("zahlen-lernen|wildtiere"), 2)

    def test_sitemap_includes_wildtiere_once_per_locale(self):
        root = ET.fromstring(read("sitemap.xml"))
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls = [loc.text for loc in root.findall("sm:url/sm:loc", ns)]
        self.assertEqual(urls.count(f"{ORIGIN}/wildtiere"), 1)
        self.assertEqual(urls.count(f"{ORIGIN}/en/wild-animals"), 1)
        self.assertEqual(
            urls.index(f"{ORIGIN}/wildtiere"), urls.index(f"{ORIGIN}/zahlen-lernen") + 1)
        self.assertEqual(
            urls.index(f"{ORIGIN}/en/wild-animals"),
            urls.index(f"{ORIGIN}/en/numbers") + 1)


class WildtiereEnglishBuildTests(unittest.TestCase):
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
        cls.de = (cls.root / "wildtiere.html").read_text(encoding="utf-8")
        cls.en = (cls.root / "en" / "wild-animals.html").read_text(encoding="utf-8")

    def alternates(self, page):
        return re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)">', page)

    def test_hreflang_set_is_identical_and_reciprocal_in_both_locales(self):
        expected = [("de", f"{ORIGIN}/wildtiere"),
                    ("en", f"{ORIGIN}/en/wild-animals"),
                    ("x-default", f"{ORIGIN}/wildtiere")]
        self.assertEqual(self.alternates(self.de), expected)
        self.assertEqual(self.alternates(self.en), expected)

    def test_english_page_is_fully_localised(self):
        self.assertIn('<html lang="en">', self.en)
        self.assertIn(
            "<title>Free printable wild animal coloring pages | Ausmalwiese</title>",
            self.en)
        self.assertIn(
            f'<link rel="canonical" href="{ORIGIN}/en/wild-animals">', self.en)
        self.assertIn(
            '<h1 id="category-title">Free printable wild animal coloring pages</h1>',
            self.en)
        self.assertIn("Wild animal coloring pages for kids: Discover the lion",
                      self.en)
        self.assertIn("From the forest to the savanna: coloring wild animals", self.en)
        self.assertIn("Whether it is a lion with a big mane", self.en)
        self.assertNotRegex(
            self.en, r"Malvorlagen|Drucken|Datenschutz|Startseite|Ausmalbilder|Vorschule")

    def test_english_json_ld_points_at_english_urls(self):
        match = re.search(
            r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>',
            self.en, re.S)
        self.assertIsNotNone(match)
        data = json.loads(match.group(1))
        items = data["itemListElement"]
        self.assertEqual(
            [(item["name"], item["item"]) for item in items],
            [("Home", f"{ORIGIN}/en/"),
             ("Animals", f"{ORIGIN}/en/animals"),
             ("Wild animals", f"{ORIGIN}/en/wild-animals")])


if __name__ == "__main__":
    unittest.main()
