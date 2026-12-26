"""Offline contract for the dedicated /lesen topic landing page (#792)."""

import json
import re
import shutil
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://ausmalwiese.de"
SEED_IDS = ("9425713", "1521416", "6925559")
DESCRIPTION = ("Kostenlose Lesen-Ausmalbilder für Kinder: Kinder beim Lesen, Bücher und kleine Geschichten entdecken und direkt auf A4 ausdrucken.")
INTRO = ("Lesen-Ausmalbilder für Kinder: Entdecke einen Jungen und ein Mädchen, die zusammen in einem Buch lesen, ein Mädchen liest ein Buch und ein Junge liest ein Buch. Wähle ein Motiv aus und drucke es kostenlos auf A4 aus.")


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class LesenLandingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = read("lesen.html")
        cls.buchstaben = read("buchstaben.html")

    def initial_gallery(self):
        match = re.search(
            r"<div class=\"gallery\" data-topic-gallery aria-live=\"polite\">(.*?)</div>",
            self.page, re.S)
        self.assertIsNotNone(match)
        return match.group(1)

    def test_unique_metadata_and_exact_self_canonical(self):
        self.assertIn(
            "<title>Kostenlose Lesen-Ausmalbilder zum Ausdrucken | Ausmalwiese</title>",
            self.page)
        self.assertEqual(
            self.page.count(f"<link rel=\"canonical\" href=\"{ORIGIN}/lesen\">"), 1)
        self.assertIn(
            "<h1 id=\"category-title\">Kostenlose Lesen-Ausmalbilder zum Ausdrucken</h1>",
            self.page)
        self.assertIn(f"<meta name=\"description\" content=\"{DESCRIPTION}\">", self.page)
        self.assertIn(f"<meta property=\"og:description\" content=\"{DESCRIPTION}\">", self.page)
        self.assertIn(f"<meta property=\"og:url\" content=\"{ORIGIN}/lesen\">", self.page)
        self.assertIn(
            f"<meta property=\"og:image\" content=\"{ORIGIN}/assets/lesen-topic-hero.webp\">",
            self.page)
        self.assertNotIn("content=\"noindex\"", self.page)
        self.assertIn("data-topic-page=\"lesen\"", self.page)

    def test_unique_copy_is_not_buchstaben_text_with_swapped_noun(self):
        self.assertIn(INTRO, self.page)
        self.assertIn("Geschichten, die beim Ausmalen lebendig werden", self.page)
        self.assertIn("Lesen öffnet die Tür zu fremden Welten", self.page)
        sibling_intro = re.search(
            r"<div class=\"category-hero-copy[^\"]*\">.*?<p>(.*?)</p>",
            self.buchstaben, re.S).group(1)
        self.assertNotEqual(INTRO, sibling_intro)
        self.assertNotIn("Nikolaus", self.page)
        self.assertNotIn("Cupcake", self.page)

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
             ("Lesen", f"{ORIGIN}/lesen")])
        self.assertIn(
            "<ol><li><a href=\"/\">Startseite</a></li>"
            "<li><a href=\"/lernen\">Lernen</a></li>"
            "<li><span aria-current=\"page\">Lesen</span></li></ol>",
            self.page)

    def test_three_static_seed_cards_are_real_crawlable_html(self):
        cards = re.findall(
            r"<article class=\"coloring-card\">(.*?)</article>",
            self.initial_gallery(), re.S)
        self.assertEqual(len(cards), 3)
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
        self.assertEqual(len(set(found)), 3)

    def test_routing_and_internal_links_point_only_to_canonical_route(self):
        self.assertIn("lesen: \"/lesen\"", read("js/category-topic-discovery.js"))
        for script in ("js/app.js", "js/topic-landing.js"):
            source = read(script)
            self.assertIn("lesen: \"/lesen\"", source)
            self.assertIn("TOPIC_LANDING_ROUTES", source)
        index = read("index.html")
        self.assertIn("data-static-topic=\"lesen\"", index)
        self.assertIn("href=\"/lesen\"", index)
        for page in (index, self.page):
            self.assertNotIn("topic=lesen", page)
            self.assertNotIn("?topic=lesen", page)

    def test_container_and_clean_route_include_lesen(self):
        self.assertIn("lesen.html", read("Dockerfile"))
        nginx = read("deploy/nginx.conf")
        self.assertIn("verkehrsmittel|nikolaus|kuchen-suesses|lesen", nginx)
        self.assertEqual(nginx.count("verkehrsmittel|nikolaus|kuchen-suesses|lesen"), 2)
        self.assertIn("cakes-and-sweets|reading", nginx)
        self.assertIn("\"/en/lesen\" \"/en/reading\";", nginx)

    def test_sitemap_includes_lesen_once_per_locale(self):
        root = ET.fromstring(read("sitemap.xml"))
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls = [loc.text for loc in root.findall("sm:url/sm:loc", ns)]
        self.assertEqual(urls.count(f"{ORIGIN}/lesen"), 1)
        self.assertEqual(urls.count(f"{ORIGIN}/en/reading"), 1)
        self.assertEqual(
            urls.index(f"{ORIGIN}/lesen"), urls.index(f"{ORIGIN}/kuchen-suesses") + 1)
        self.assertEqual(
            urls.index(f"{ORIGIN}/en/reading"),
            urls.index(f"{ORIGIN}/en/cakes-and-sweets") + 1)


class LesenEnglishBuildTests(unittest.TestCase):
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
        cls.de = (cls.root / "lesen.html").read_text(encoding="utf-8")
        cls.en = (cls.root / "en" / "reading.html").read_text(encoding="utf-8")

    def alternates(self, page):
        return re.findall(r"<link rel=\"alternate\" hreflang=\"([^\"]+)\" href=\"([^\"]+)\">", page)

    def test_hreflang_set_is_identical_and_reciprocal_in_both_locales(self):
        expected = [("de", f"{ORIGIN}/lesen"),
                    ("en", f"{ORIGIN}/en/reading"),
                    ("x-default", f"{ORIGIN}/lesen")]
        self.assertEqual(self.alternates(self.de), expected)
        self.assertEqual(self.alternates(self.en), expected)

    def test_english_page_is_fully_localised(self):
        self.assertIn("<html lang=\"en\">", self.en)
        self.assertIn(
            "<title>Free printable reading coloring pages | Ausmalwiese</title>",
            self.en)
        self.assertIn(
            f"<link rel=\"canonical\" href=\"{ORIGIN}/en/reading\">", self.en)
        self.assertIn(
            "<h1 id=\"category-title\">Free printable reading coloring pages</h1>",
            self.en)
        self.assertIn("Reading coloring pages for kids: Discover a boy and a girl reading a book together, a girl reading a book and a boy reading a book",
                      self.en)
        self.assertIn("Stories that come alive while coloring", self.en)
        self.assertIn("Reading opens the door to other worlds", self.en)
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
             ("Learning", f"{ORIGIN}/en/learning"),
             ("Reading", f"{ORIGIN}/en/reading")])


if __name__ == "__main__":
    unittest.main()
