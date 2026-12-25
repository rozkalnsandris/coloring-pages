"""Offline contract for the dedicated /sankt-martin topic landing page (#733)."""

import json
import re
import shutil
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://ausmalwiese.de"
SEED_IDS = ("5504139", "6194556", "9492909", "1162107", "0991097", "3036827")
DESCRIPTION = ("Kostenlose Sankt Martin-Ausmalbilder für Kinder: Sankt Martin auf "
               "dem Pferd, leuchtende Laternen, die Martinsgans und den Martinszug "
               "entdecken und direkt auf A4 ausdrucken.")
INTRO = ("Sankt Martin-Ausmalbilder für Kinder: Entdecke Sankt Martin auf dem Pferd, "
         "der seinen Mantel mit dem frierenden Bettler teilt, Kinder mit leuchtenden "
         "Laternen beim Martinszug und die weiße Martinsgans. Dazu gibt es viele "
         "Laternen zum Ausmalen – mit Fuchs, Igel und Eule oder mit Mond und Sternen. "
         "Wähle ein Motiv aus, öffne die Vorschau und drucke die Malvorlage kostenlos "
         "auf A4 aus.")


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class SanktMartinLandingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = read("sankt-martin.html")
        cls.herbst = read("herbst.html")

    def initial_gallery(self):
        match = re.search(
            r'<div class="gallery" data-topic-gallery aria-live="polite">(.*?)</div>',
            self.page, re.S)
        self.assertIsNotNone(match)
        return match.group(1)

    def test_unique_metadata_and_exact_self_canonical(self):
        self.assertIn(
            "<title>Kostenlose Sankt Martin-Ausmalbilder zum Ausdrucken | Ausmalwiese</title>",
            self.page)
        self.assertEqual(
            self.page.count(f'<link rel="canonical" href="{ORIGIN}/sankt-martin">'), 1)
        self.assertIn(
            '<h1 id="category-title">Kostenlose Sankt Martin-Ausmalbilder zum Ausdrucken</h1>',
            self.page)
        self.assertIn(f'<meta name="description" content="{DESCRIPTION}">', self.page)
        self.assertIn(f'<meta property="og:description" content="{DESCRIPTION}">', self.page)
        self.assertIn(f'<meta property="og:url" content="{ORIGIN}/sankt-martin">', self.page)
        self.assertIn(
            f'<meta property="og:image" content="{ORIGIN}/assets/sankt-martin-topic-hero.webp">',
            self.page)
        self.assertNotIn('content="noindex"', self.page)
        self.assertIn('data-topic-page="sankt-martin"', self.page)

    def test_unique_copy_is_not_herbst_text_with_swapped_noun(self):
        self.assertIn(INTRO, self.page)
        self.assertIn("Teilen wie Sankt Martin: Laternen, Weckmann und Martinsfeuer", self.page)
        self.assertIn("Am Martinsfeuer wird es danach gemütlich warm", self.page)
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
             ("Jahreszeiten & Feste", f"{ORIGIN}/jahreszeiten"),
             ("Sankt Martin", f"{ORIGIN}/sankt-martin")])
        self.assertIn(
            '<ol><li><a href="/">Startseite</a></li>'
            '<li><a href="/jahreszeiten">Jahreszeiten &amp; Feste</a></li>'
            '<li><span aria-current="page">Sankt Martin</span></li></ol>',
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
        self.assertIn('"sankt-martin": "/sankt-martin"', read("js/category-topic-discovery.js"))
        for script in ("js/app.js", "js/topic-landing.js"):
            source = read(script)
            self.assertIn('"sankt-martin": "/sankt-martin"', source)
            self.assertIn("TOPIC_LANDING_ROUTES", source)
        index = read("index.html")
        self.assertIn('data-static-topic="sankt-martin"', index)
        self.assertIn('href="/sankt-martin"', index)
        for page in (index, self.page):
            self.assertNotIn("topic=sankt-martin", page)
            self.assertNotIn("?topic=sankt-martin", page)

    def test_container_and_clean_route_include_sankt_martin(self):
        self.assertIn("sankt-martin.html", read("Dockerfile"))
        nginx = read("deploy/nginx.conf")
        self.assertIn("buchstaben|sankt-martin", nginx)
        self.assertEqual(nginx.count("buchstaben|sankt-martin"), 2)

    def test_sitemap_includes_sankt_martin_once_per_locale(self):
        root = ET.fromstring(read("sitemap.xml"))
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls = [loc.text for loc in root.findall("sm:url/sm:loc", ns)]
        self.assertEqual(urls.count(f"{ORIGIN}/sankt-martin"), 1)
        self.assertEqual(urls.count(f"{ORIGIN}/en/st-martins-day"), 1)
        self.assertEqual(
            urls.index(f"{ORIGIN}/sankt-martin"), urls.index(f"{ORIGIN}/buchstaben") + 1)
        self.assertEqual(
            urls.index(f"{ORIGIN}/en/st-martins-day"),
            urls.index(f"{ORIGIN}/en/letters") + 1)


class SanktMartinEnglishBuildTests(unittest.TestCase):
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
        cls.de = (cls.root / "sankt-martin.html").read_text(encoding="utf-8")
        cls.en = (cls.root / "en" / "st-martins-day.html").read_text(encoding="utf-8")

    def alternates(self, page):
        return re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)">', page)

    def test_hreflang_set_is_identical_and_reciprocal_in_both_locales(self):
        expected = [("de", f"{ORIGIN}/sankt-martin"),
                    ("en", f"{ORIGIN}/en/st-martins-day"),
                    ("x-default", f"{ORIGIN}/sankt-martin")]
        self.assertEqual(self.alternates(self.de), expected)
        self.assertEqual(self.alternates(self.en), expected)

    def test_english_page_is_fully_localised(self):
        self.assertIn('<html lang="en">', self.en)
        self.assertIn(
            "<title>Free printable St. Martin’s Day coloring pages | Ausmalwiese</title>",
            self.en)
        self.assertIn(
            f'<link rel="canonical" href="{ORIGIN}/en/st-martins-day">', self.en)
        self.assertIn(
            '<h1 id="category-title">Free printable St. Martin’s Day coloring pages</h1>',
            self.en)
        self.assertIn("St. Martin’s Day coloring pages for kids: Discover St. Martin on",
                      self.en)
        self.assertIn("Sharing like St. Martin: lanterns, Weckmann and the bonfire", self.en)
        self.assertIn("On 11 November, children walk through the streets singing", self.en)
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
             ("Seasons & holidays", f"{ORIGIN}/en/seasons"),
             ("St. Martin’s Day", f"{ORIGIN}/en/st-martins-day")])


if __name__ == "__main__":
    unittest.main()
