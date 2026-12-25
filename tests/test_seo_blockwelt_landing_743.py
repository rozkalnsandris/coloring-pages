"""Offline contract for the dedicated /blockwelt topic landing page (#743)."""

import json
import re
import shutil
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://ausmalwiese.de"
SEED_IDS = ("3093416", "5870306", "2503920", "4984739", "2554983", "2417056")
DESCRIPTION = ("Kostenlose Blockwelt-Ausmalbilder für Kinder: Blockfreunde, "
               "Steve, blockige Abenteurer und Baumeister entdecken und "
               "direkt auf A4 ausdrucken.")
INTRO = ("Blockwelt-Ausmalbilder für Kinder: Entdecke die großen und kleinen "
         "Blockfreunde, Baby-Blockfreunde und ihre Mamas – dazu Steve, einen "
         "blockigen Baumeister und Abenteurer mit Spitzhacke und Wolf. Sogar "
         "ein Minecraft-Kuchen wartet darauf, bunt zu werden. Wähle ein "
         "Motiv aus und drucke es kostenlos auf A4 aus.")


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class BlockweltLandingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = read("blockwelt.html")
        cls.herbst = read("herbst.html")

    def initial_gallery(self):
        match = re.search(
            r"<div class=\"gallery\" data-topic-gallery aria-live=\"polite\">(.*?)</div>",
            self.page, re.S)
        self.assertIsNotNone(match)
        return match.group(1)

    def test_unique_metadata_and_exact_self_canonical(self):
        self.assertIn(
            "<title>Kostenlose Blockwelt-Ausmalbilder zum Ausdrucken | Ausmalwiese</title>",
            self.page)
        self.assertEqual(
            self.page.count(f"<link rel=\"canonical\" href=\"{ORIGIN}/blockwelt\">"), 1)
        self.assertIn(
            "<h1 id=\"category-title\">Kostenlose Blockwelt-Ausmalbilder zum Ausdrucken</h1>",
            self.page)
        self.assertIn(f"<meta name=\"description\" content=\"{DESCRIPTION}\">", self.page)
        self.assertIn(f"<meta property=\"og:description\" content=\"{DESCRIPTION}\">", self.page)
        self.assertIn(f"<meta property=\"og:url\" content=\"{ORIGIN}/blockwelt\">", self.page)
        self.assertIn(
            f"<meta property=\"og:image\" content=\"{ORIGIN}/assets/blockwelt-topic-hero.webp\">",
            self.page)
        self.assertNotIn("content=\"noindex\"", self.page)
        self.assertIn("data-topic-page=\"blockwelt\"", self.page)

    def test_unique_copy_is_not_herbst_text_with_swapped_noun(self):
        self.assertIn(INTRO, self.page)
        self.assertIn("Bauen, erkunden, ausmalen: Abenteuer in der Blockwelt", self.page)
        self.assertIn("malt das Blockwelt-Blatt nach Zahlen aus", self.page)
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
             ("Blockwelt", f"{ORIGIN}/blockwelt")])
        self.assertIn(
            "<ol><li><a href=\"/\">Startseite</a></li>"
            "<li><a href=\"/figuren\">Figuren &amp; Helden</a></li>"
            "<li><span aria-current=\"page\">Blockwelt</span></li></ol>",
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
        self.assertIn("blockwelt: \"/blockwelt\"", read("js/category-topic-discovery.js"))
        for script in ("js/app.js", "js/topic-landing.js"):
            source = read(script)
            self.assertIn("blockwelt: \"/blockwelt\"", source)
            self.assertIn("TOPIC_LANDING_ROUTES", source)
        index = read("index.html")
        self.assertIn("data-static-topic=\"blockwelt\"", index)
        self.assertIn("href=\"/blockwelt\"", index)
        for page in (index, self.page):
            self.assertNotIn("topic=blockwelt", page)
            self.assertNotIn("?topic=blockwelt", page)

    def test_container_and_clean_route_include_blockwelt(self):
        self.assertIn("blockwelt.html", read("Dockerfile"))
        nginx = read("deploy/nginx.conf")
        self.assertIn("haustiere|blockwelt", nginx)
        self.assertEqual(nginx.count("haustiere|blockwelt"), 2)

    def test_sitemap_includes_blockwelt_once_per_locale(self):
        root = ET.fromstring(read("sitemap.xml"))
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls = [loc.text for loc in root.findall("sm:url/sm:loc", ns)]
        self.assertEqual(urls.count(f"{ORIGIN}/blockwelt"), 1)
        self.assertEqual(urls.count(f"{ORIGIN}/en/block-world"), 1)
        self.assertEqual(
            urls.index(f"{ORIGIN}/blockwelt"), urls.index(f"{ORIGIN}/haustiere") + 1)
        self.assertEqual(
            urls.index(f"{ORIGIN}/en/block-world"),
            urls.index(f"{ORIGIN}/en/pets") + 1)


class BlockweltEnglishBuildTests(unittest.TestCase):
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
        cls.de = (cls.root / "blockwelt.html").read_text(encoding="utf-8")
        cls.en = (cls.root / "en" / "block-world.html").read_text(encoding="utf-8")

    def alternates(self, page):
        return re.findall(r"<link rel=\"alternate\" hreflang=\"([^\"]+)\" href=\"([^\"]+)\">", page)

    def test_hreflang_set_is_identical_and_reciprocal_in_both_locales(self):
        expected = [("de", f"{ORIGIN}/blockwelt"),
                    ("en", f"{ORIGIN}/en/block-world"),
                    ("x-default", f"{ORIGIN}/blockwelt")]
        self.assertEqual(self.alternates(self.de), expected)
        self.assertEqual(self.alternates(self.en), expected)

    def test_english_page_is_fully_localised(self):
        self.assertIn("<html lang=\"en\">", self.en)
        self.assertIn(
            "<title>Free printable block world coloring pages | Ausmalwiese</title>",
            self.en)
        self.assertIn(
            f"<link rel=\"canonical\" href=\"{ORIGIN}/en/block-world\">", self.en)
        self.assertIn(
            "<h1 id=\"category-title\">Free printable block world coloring pages</h1>",
            self.en)
        self.assertIn("Block world coloring pages for kids: Discover the big and little",
                      self.en)
        self.assertIn("Build, explore, color: adventures in the block world", self.en)
        self.assertIn("In the block world, everything is made of blocks", self.en)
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
             ("Block world", f"{ORIGIN}/en/block-world")])


if __name__ == "__main__":
    unittest.main()
