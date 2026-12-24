"""Offline contract for the dedicated /zahlen-lernen topic landing page (#722)."""

import json
import re
import shutil
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://ausmalwiese.de"
SEED_IDS = ("7801858", "6828876", "4470924", "2212255", "6275812", "1771914")
DESCRIPTION = ("Kostenlose Zahlen lernen-Ausmalbilder für Kinder: Zahlen schreiben, "
               "Gegenstände zählen, Mengen vergleichen und weitere Übungen entdecken "
               "und direkt auf A4 ausdrucken.")
INTRO = ("Zahlen lernen-Ausmalbilder für Kinder: Entdecke Übungsblätter zu den "
         "Zahlen 1 bis 5 – Zahlen schreiben, Äpfel, Blumen und Pilze zählen, "
         "Mengen vergleichen und Zahlen zerlegen. Dazu kommen Zählaufgaben zu "
         "den Jahreszeiten, von Frühlingsblumen bis zu Weihnachtsmotiven. "
         "Wähle ein Blatt aus, öffne die Vorschau und drucke die Malvorlage "
         "kostenlos auf A4 aus.")


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class ZahlenLernenLandingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = read("zahlen-lernen.html")
        cls.herbst = read("herbst.html")

    def initial_gallery(self):
        match = re.search(
            r'<div class="gallery" data-topic-gallery aria-live="polite">(.*?)</div>',
            self.page, re.S)
        self.assertIsNotNone(match)
        return match.group(1)

    def test_unique_metadata_and_exact_self_canonical(self):
        self.assertIn(
            "<title>Kostenlose Zahlen lernen-Ausmalbilder zum Ausdrucken | Ausmalwiese</title>",
            self.page)
        self.assertEqual(
            self.page.count(f'<link rel="canonical" href="{ORIGIN}/zahlen-lernen">'), 1)
        self.assertIn(
            '<h1 id="category-title">Kostenlose Zahlen lernen-Ausmalbilder zum Ausdrucken</h1>',
            self.page)
        self.assertIn(f'<meta name="description" content="{DESCRIPTION}">', self.page)
        self.assertIn(f'<meta property="og:description" content="{DESCRIPTION}">', self.page)
        self.assertIn(f'<meta property="og:url" content="{ORIGIN}/zahlen-lernen">', self.page)
        self.assertIn(
            f'<meta property="og:image" content="{ORIGIN}/assets/zahlen-lernen-topic-hero.webp">',
            self.page)
        self.assertNotIn('content="noindex"', self.page)
        self.assertIn('data-topic-page="zahlen-lernen"', self.page)

    def test_unique_copy_is_not_herbst_text_with_swapped_noun(self):
        self.assertIn(INTRO, self.page)
        self.assertIn("Zahlen üben mit Spaß: vom Zählen bis zum Zerlegen", self.page)
        self.assertIn("das erste Gefühl fürs Rechnen", self.page)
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
             ("Lernen", f"{ORIGIN}/lernen"),
             ("Zahlen lernen", f"{ORIGIN}/zahlen-lernen")])
        self.assertIn(
            '<ol><li><a href="/">Startseite</a></li>'
            '<li><a href="/lernen">Lernen</a></li>'
            '<li><span aria-current="page">Zahlen lernen</span></li></ol>',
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
        # The hyphenated slug needs a quoted key in the JS route maps.
        self.assertIn('"zahlen-lernen": "/zahlen-lernen"', read("js/category-topic-discovery.js"))
        for script in ("js/app.js", "js/topic-landing.js"):
            source = read(script)
            self.assertIn('"zahlen-lernen": "/zahlen-lernen"', source)
            self.assertIn("TOPIC_LANDING_ROUTES", source)
        index = read("index.html")
        self.assertIn('data-static-topic="zahlen-lernen"', index)
        self.assertIn('href="/zahlen-lernen"', index)
        for page in (index, self.page):
            self.assertNotIn("topic=zahlen-lernen", page)
            self.assertNotIn("?topic=zahlen-lernen", page)

    def test_container_and_clean_route_include_zahlen_lernen(self):
        self.assertIn("zahlen-lernen.html", read("Dockerfile"))
        nginx = read("deploy/nginx.conf")
        self.assertIn("meerestiere|weltraum|zahlen-lernen", nginx)
        self.assertEqual(nginx.count("weltraum|zahlen-lernen"), 2)

    def test_sitemap_includes_zahlen_lernen_once_per_locale(self):
        root = ET.fromstring(read("sitemap.xml"))
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls = [loc.text for loc in root.findall("sm:url/sm:loc", ns)]
        self.assertEqual(urls.count(f"{ORIGIN}/zahlen-lernen"), 1)
        self.assertEqual(urls.count(f"{ORIGIN}/en/zahlen-lernen"), 1)
        self.assertEqual(
            urls.index(f"{ORIGIN}/zahlen-lernen"), urls.index(f"{ORIGIN}/weltraum") + 1)
        self.assertEqual(
            urls.index(f"{ORIGIN}/en/zahlen-lernen"),
            urls.index(f"{ORIGIN}/en/weltraum") + 1)


class ZahlenLernenEnglishBuildTests(unittest.TestCase):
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
        cls.de = (cls.root / "zahlen-lernen.html").read_text(encoding="utf-8")
        cls.en = (cls.root / "en" / "zahlen-lernen.html").read_text(encoding="utf-8")

    def alternates(self, page):
        return re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)">', page)

    def test_hreflang_set_is_identical_and_reciprocal_in_both_locales(self):
        expected = [("de", f"{ORIGIN}/zahlen-lernen"),
                    ("en", f"{ORIGIN}/en/zahlen-lernen"),
                    ("x-default", f"{ORIGIN}/zahlen-lernen")]
        self.assertEqual(self.alternates(self.de), expected)
        self.assertEqual(self.alternates(self.en), expected)

    def test_english_page_is_fully_localised(self):
        self.assertIn('<html lang="en">', self.en)
        self.assertIn(
            "<title>Free printable numbers coloring pages | Ausmalwiese</title>",
            self.en)
        self.assertIn(
            f'<link rel="canonical" href="{ORIGIN}/en/zahlen-lernen">', self.en)
        self.assertIn(
            '<h1 id="category-title">Free printable numbers coloring pages</h1>',
            self.en)
        self.assertIn("Learning numbers coloring pages for kids: Discover worksheets",
                      self.en)
        self.assertIn("Practicing numbers with fun: from counting to splitting", self.en)
        self.assertIn("Each number has its own worksheets", self.en)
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
             ("Learning", f"{ORIGIN}/en/lernen"),
             ("Learning numbers", f"{ORIGIN}/en/zahlen-lernen")])


if __name__ == "__main__":
    unittest.main()
