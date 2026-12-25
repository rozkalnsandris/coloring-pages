"""Offline contract for the dedicated /menschen topic landing page (#736)."""

import json
import re
import shutil
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://ausmalwiese.de"
SEED_IDS = ("5655879", "7849592", "4209902", "1871102", "6169883", "3535591")
DESCRIPTION = ("Kostenlose Menschen-Ausmalbilder für Kinder: Jungen und Mädchen "
               "beim Spielen, Winken, Fahrradfahren und Lesen entdecken und "
               "direkt auf A4 ausdrucken.")
INTRO = ("Menschen-Ausmalbilder für Kinder: Entdecke Jungen und Mädchen beim "
         "Spielen, Winken und Lachen – beim Fußballspielen, Fahrradfahren, "
         "Keksebacken, Malen und Bücherlesen. Ein Junge und ein Mädchen pflanzen "
         "einen Baum, lassen einen Drachen steigen und bauen eine Sandburg. "
         "Wähle ein Motiv aus und drucke es kostenlos auf A4 aus.")


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class MenschenLandingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = read("menschen.html")
        cls.herbst = read("herbst.html")

    def initial_gallery(self):
        match = re.search(
            r'<div class="gallery" data-topic-gallery aria-live="polite">(.*?)</div>',
            self.page, re.S)
        self.assertIsNotNone(match)
        return match.group(1)

    def test_unique_metadata_and_exact_self_canonical(self):
        self.assertIn(
            "<title>Kostenlose Menschen-Ausmalbilder zum Ausdrucken | Ausmalwiese</title>",
            self.page)
        self.assertEqual(
            self.page.count(f'<link rel="canonical" href="{ORIGIN}/menschen">'), 1)
        self.assertIn(
            '<h1 id="category-title">Kostenlose Menschen-Ausmalbilder zum Ausdrucken</h1>',
            self.page)
        self.assertIn(f'<meta name="description" content="{DESCRIPTION}">', self.page)
        self.assertIn(f'<meta property="og:description" content="{DESCRIPTION}">', self.page)
        self.assertIn(f'<meta property="og:url" content="{ORIGIN}/menschen">', self.page)
        self.assertIn(
            f'<meta property="og:image" content="{ORIGIN}/assets/menschen-topic-hero.webp">',
            self.page)
        self.assertNotIn('content="noindex"', self.page)
        self.assertIn('data-topic-page="menschen"', self.page)

    def test_unique_copy_is_not_herbst_text_with_swapped_noun(self):
        self.assertIn(INTRO, self.page)
        self.assertIn("Jungen und Mädchen: Spielen, lachen, zusammen wachsen", self.page)
        self.assertIn("zum Verschenken oder für die eigene Bilderwand", self.page)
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
             ("Figuren & Helden", f"{ORIGIN}/figuren"),
             ("Menschen", f"{ORIGIN}/menschen")])
        self.assertIn(
            '<ol><li><a href="/">Startseite</a></li>'
            '<li><a href="/figuren">Figuren &amp; Helden</a></li>'
            '<li><span aria-current="page">Menschen</span></li></ol>',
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
        self.assertIn('menschen: "/menschen"', read("js/category-topic-discovery.js"))
        for script in ("js/app.js", "js/topic-landing.js"):
            source = read(script)
            self.assertIn('menschen: "/menschen"', source)
            self.assertIn("TOPIC_LANDING_ROUTES", source)
        index = read("index.html")
        self.assertIn('data-static-topic="menschen"', index)
        self.assertIn('href="/menschen"', index)
        for page in (index, self.page):
            self.assertNotIn("topic=menschen", page)
            self.assertNotIn("?topic=menschen", page)

    def test_container_and_clean_route_include_menschen(self):
        self.assertIn("menschen.html", read("Dockerfile"))
        nginx = read("deploy/nginx.conf")
        self.assertIn("sankt-martin|menschen", nginx)
        self.assertEqual(nginx.count("sankt-martin|menschen"), 2)

    def test_sitemap_includes_menschen_once_per_locale(self):
        root = ET.fromstring(read("sitemap.xml"))
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls = [loc.text for loc in root.findall("sm:url/sm:loc", ns)]
        self.assertEqual(urls.count(f"{ORIGIN}/menschen"), 1)
        self.assertEqual(urls.count(f"{ORIGIN}/en/menschen"), 1)
        self.assertEqual(
            urls.index(f"{ORIGIN}/menschen"), urls.index(f"{ORIGIN}/sankt-martin") + 1)
        self.assertEqual(
            urls.index(f"{ORIGIN}/en/menschen"),
            urls.index(f"{ORIGIN}/en/sankt-martin") + 1)


class MenschenEnglishBuildTests(unittest.TestCase):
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
        cls.de = (cls.root / "menschen.html").read_text(encoding="utf-8")
        cls.en = (cls.root / "en" / "menschen.html").read_text(encoding="utf-8")

    def alternates(self, page):
        return re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)">', page)

    def test_hreflang_set_is_identical_and_reciprocal_in_both_locales(self):
        expected = [("de", f"{ORIGIN}/menschen"),
                    ("en", f"{ORIGIN}/en/menschen"),
                    ("x-default", f"{ORIGIN}/menschen")]
        self.assertEqual(self.alternates(self.de), expected)
        self.assertEqual(self.alternates(self.en), expected)

    def test_english_page_is_fully_localised(self):
        self.assertIn('<html lang="en">', self.en)
        self.assertIn(
            "<title>Free printable people coloring pages | Ausmalwiese</title>",
            self.en)
        self.assertIn(
            f'<link rel="canonical" href="{ORIGIN}/en/menschen">', self.en)
        self.assertIn(
            '<h1 id="category-title">Free printable people coloring pages</h1>',
            self.en)
        self.assertIn("People coloring pages for kids: Discover boys and girls",
                      self.en)
        self.assertIn("Boys and girls: playing, laughing, growing together", self.en)
        self.assertIn("On the people pages, children appear just as they like to be", self.en)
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
             ("Characters & heroes", f"{ORIGIN}/en/figuren"),
             ("People", f"{ORIGIN}/en/menschen")])


if __name__ == "__main__":
    unittest.main()
