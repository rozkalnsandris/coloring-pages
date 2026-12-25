"""Offline contract for the dedicated /haustiere topic landing page (#740)."""

import json
import re
import shutil
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://ausmalwiese.de"
SEED_IDS = ("0254850", "1468005", "0821068", "8291383", "4659593", "4071528")
DESCRIPTION = ("Kostenlose Haustiere-Ausmalbilder für Kinder: Hunde, Katzen, "
               "Kaninchen und einen Goldfisch entdecken und direkt auf A4 "
               "ausdrucken.")
INTRO = ("Haustiere-Ausmalbilder für Kinder: Entdecke treue Hunde, verspielte "
         "Kätzchen und flauschige Kaninchen – vom Dackel und Deutschen "
         "Schäferhund bis zur ganzen Hundefamilie. Ein Goldfisch schwimmt im "
         "runden Glas, das Kätzchen spielt im Herbstlaub und auf dem "
         "Bauernhof. Wähle ein Motiv aus und drucke es kostenlos auf A4 aus.")


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class HaustiereLandingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = read("haustiere.html")
        cls.herbst = read("herbst.html")

    def initial_gallery(self):
        match = re.search(
            r"<div class=\"gallery\" data-topic-gallery aria-live=\"polite\">(.*?)</div>",
            self.page, re.S)
        self.assertIsNotNone(match)
        return match.group(1)

    def test_unique_metadata_and_exact_self_canonical(self):
        self.assertIn(
            "<title>Kostenlose Haustiere-Ausmalbilder zum Ausdrucken | Ausmalwiese</title>",
            self.page)
        self.assertEqual(
            self.page.count(f"<link rel=\"canonical\" href=\"{ORIGIN}/haustiere\">"), 1)
        self.assertIn(
            "<h1 id=\"category-title\">Kostenlose Haustiere-Ausmalbilder zum Ausdrucken</h1>",
            self.page)
        self.assertIn(f"<meta name=\"description\" content=\"{DESCRIPTION}\">", self.page)
        self.assertIn(f"<meta property=\"og:description\" content=\"{DESCRIPTION}\">", self.page)
        self.assertIn(f"<meta property=\"og:url\" content=\"{ORIGIN}/haustiere\">", self.page)
        self.assertIn(
            f"<meta property=\"og:image\" content=\"{ORIGIN}/assets/haustiere-topic-hero.webp\">",
            self.page)
        self.assertNotIn("content=\"noindex\"", self.page)
        self.assertIn("data-topic-page=\"haustiere\"", self.page)

    def test_unique_copy_is_not_herbst_text_with_swapped_noun(self):
        self.assertIn(INTRO, self.page)
        self.assertIn("Hunde, Katzen und Kaninchen: Unsere liebsten Haustiere", self.page)
        self.assertIn("zum Verschenken oder für die eigene Bilderwand", self.page)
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
             ("Tiere", f"{ORIGIN}/tiere"),
             ("Haustiere", f"{ORIGIN}/haustiere")])
        self.assertIn(
            "<ol><li><a href=\"/\">Startseite</a></li>"
            "<li><a href=\"/tiere\">Tiere</a></li>"
            "<li><span aria-current=\"page\">Haustiere</span></li></ol>",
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
        self.assertIn("haustiere: \"/haustiere\"", read("js/category-topic-discovery.js"))
        for script in ("js/app.js", "js/topic-landing.js"):
            source = read(script)
            self.assertIn("haustiere: \"/haustiere\"", source)
            self.assertIn("TOPIC_LANDING_ROUTES", source)
        index = read("index.html")
        self.assertIn("data-static-topic=\"haustiere\"", index)
        self.assertIn("href=\"/haustiere\"", index)
        for page in (index, self.page):
            self.assertNotIn("topic=haustiere", page)
            self.assertNotIn("?topic=haustiere", page)

    def test_container_and_clean_route_include_haustiere(self):
        self.assertIn("haustiere.html", read("Dockerfile"))
        nginx = read("deploy/nginx.conf")
        self.assertIn("menschen|haustiere", nginx)
        self.assertEqual(nginx.count("menschen|haustiere"), 2)

    def test_sitemap_includes_haustiere_once_per_locale(self):
        root = ET.fromstring(read("sitemap.xml"))
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls = [loc.text for loc in root.findall("sm:url/sm:loc", ns)]
        self.assertEqual(urls.count(f"{ORIGIN}/haustiere"), 1)
        self.assertEqual(urls.count(f"{ORIGIN}/en/haustiere"), 1)
        self.assertEqual(
            urls.index(f"{ORIGIN}/haustiere"), urls.index(f"{ORIGIN}/menschen") + 1)
        self.assertEqual(
            urls.index(f"{ORIGIN}/en/haustiere"),
            urls.index(f"{ORIGIN}/en/menschen") + 1)


class HaustiereEnglishBuildTests(unittest.TestCase):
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
        cls.de = (cls.root / "haustiere.html").read_text(encoding="utf-8")
        cls.en = (cls.root / "en" / "haustiere.html").read_text(encoding="utf-8")

    def alternates(self, page):
        return re.findall(r"<link rel=\"alternate\" hreflang=\"([^\"]+)\" href=\"([^\"]+)\">", page)

    def test_hreflang_set_is_identical_and_reciprocal_in_both_locales(self):
        expected = [("de", f"{ORIGIN}/haustiere"),
                    ("en", f"{ORIGIN}/en/haustiere"),
                    ("x-default", f"{ORIGIN}/haustiere")]
        self.assertEqual(self.alternates(self.de), expected)
        self.assertEqual(self.alternates(self.en), expected)

    def test_english_page_is_fully_localised(self):
        self.assertIn("<html lang=\"en\">", self.en)
        self.assertIn(
            "<title>Free printable pet coloring pages | Ausmalwiese</title>",
            self.en)
        self.assertIn(
            f"<link rel=\"canonical\" href=\"{ORIGIN}/en/haustiere\">", self.en)
        self.assertIn(
            "<h1 id=\"category-title\">Free printable pet coloring pages</h1>",
            self.en)
        self.assertIn("Pet coloring pages for kids: Discover loyal dogs",
                      self.en)
        self.assertIn("Dogs, cats and rabbits: our favorite pets", self.en)
        self.assertIn("The pet pages feature the most popular animal friends", self.en)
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
             ("Animals", f"{ORIGIN}/en/tiere"),
             ("Pets", f"{ORIGIN}/en/haustiere")])


if __name__ == "__main__":
    unittest.main()
