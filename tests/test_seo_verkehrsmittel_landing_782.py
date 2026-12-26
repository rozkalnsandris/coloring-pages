"""Offline contract for the dedicated /verkehrsmittel topic landing page (#782)."""

import json
import re
import shutil
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://ausmalwiese.de"
SEED_IDS = ("6866131", "1481647", "2445828", "0495095", "7554230", "verkehrsmittel-wege-zuordnen-001")
DESCRIPTION = ("Kostenlose Verkehrsmittel-Ausmalbilder für Kinder: Heißluftballon, Segelboot, Flugzeug und Bus entdecken und direkt auf A4 ausdrucken.")
INTRO = ("Verkehrsmittel-Ausmalbilder für Kinder: Entdecke eine Dampflokomotive mit Wagen, einen Heißluftballon mit Korb, ein Segelboot, ein Flugzeug, einen Bus und eine Zuordnungsaufgabe rund um Verkehrsmittel und ihre Wege. Wähle ein Motiv aus und drucke es kostenlos auf A4 aus.")


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class VerkehrsmittelLandingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = read("verkehrsmittel.html")
        cls.baufahrzeuge = read("baufahrzeuge.html")

    def initial_gallery(self):
        match = re.search(
            r"<div class=\"gallery\" data-topic-gallery aria-live=\"polite\">(.*?)</div>",
            self.page, re.S)
        self.assertIsNotNone(match)
        return match.group(1)

    def test_unique_metadata_and_exact_self_canonical(self):
        self.assertIn(
            "<title>Kostenlose Verkehrsmittel-Ausmalbilder zum Ausdrucken | Ausmalwiese</title>",
            self.page)
        self.assertEqual(
            self.page.count(f"<link rel=\"canonical\" href=\"{ORIGIN}/verkehrsmittel\">"), 1)
        self.assertIn(
            "<h1 id=\"category-title\">Kostenlose Verkehrsmittel-Ausmalbilder zum Ausdrucken</h1>",
            self.page)
        self.assertIn(f"<meta name=\"description\" content=\"{DESCRIPTION}\">", self.page)
        self.assertIn(f"<meta property=\"og:description\" content=\"{DESCRIPTION}\">", self.page)
        self.assertIn(f"<meta property=\"og:url\" content=\"{ORIGIN}/verkehrsmittel\">", self.page)
        self.assertIn(
            f"<meta property=\"og:image\" content=\"{ORIGIN}/assets/verkehrsmittel-topic-hero.webp\">",
            self.page)
        self.assertNotIn("content=\"noindex\"", self.page)
        self.assertIn("data-topic-page=\"verkehrsmittel\"", self.page)

    def test_unique_copy_is_not_baufahrzeuge_text_with_swapped_noun(self):
        self.assertIn(INTRO, self.page)
        self.assertIn("Unterwegs zu Land, zu Wasser und in der Luft", self.page)
        self.assertIn("Ob auf der Straße, auf dem Wasser oder hoch in der Luft", self.page)
        sibling_intro = re.search(
            r"<div class=\"category-hero-copy[^\"]*\">.*?<p>(.*?)</p>",
            self.baufahrzeuge, re.S).group(1)
        self.assertNotEqual(INTRO, sibling_intro)
        self.assertNotIn("Baustelle", self.page)
        self.assertNotIn("Betonmischer", self.page)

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
             ("Fahrzeuge", f"{ORIGIN}/fahrzeuge"),
             ("Verkehrsmittel", f"{ORIGIN}/verkehrsmittel")])
        self.assertIn(
            "<ol><li><a href=\"/\">Startseite</a></li>"
            "<li><a href=\"/fahrzeuge\">Fahrzeuge</a></li>"
            "<li><span aria-current=\"page\">Verkehrsmittel</span></li></ol>",
            self.page)

    def test_six_static_seed_cards_are_real_crawlable_html(self):
        cards = re.findall(
            r"<article class=\"coloring-card\">(.*?)</article>",
            self.initial_gallery(), re.S)
        self.assertEqual(len(cards), 6)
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
        self.assertEqual(len(set(found)), 6)

    def test_routing_and_internal_links_point_only_to_canonical_route(self):
        self.assertIn("verkehrsmittel: \"/verkehrsmittel\"", read("js/category-topic-discovery.js"))
        for script in ("js/app.js", "js/topic-landing.js"):
            source = read(script)
            self.assertIn("verkehrsmittel: \"/verkehrsmittel\"", source)
            self.assertIn("TOPIC_LANDING_ROUTES", source)
        index = read("index.html")
        self.assertIn("data-static-topic=\"verkehrsmittel\"", index)
        self.assertIn("href=\"/verkehrsmittel\"", index)
        for page in (index, self.page):
            self.assertNotIn("topic=verkehrsmittel", page)
            self.assertNotIn("?topic=verkehrsmittel", page)

    def test_container_and_clean_route_include_verkehrsmittel(self):
        self.assertIn("verkehrsmittel.html", read("Dockerfile"))
        nginx = read("deploy/nginx.conf")
        self.assertIn("wetter|einsatzfahrzeuge|verkehrsmittel", nginx)
        self.assertEqual(nginx.count("wetter|einsatzfahrzeuge|verkehrsmittel"), 2)
        self.assertIn("weather|emergency-vehicles|transportation", nginx)
        self.assertIn("\"/en/verkehrsmittel\" \"/en/transportation\";", nginx)

    def test_sitemap_includes_verkehrsmittel_once_per_locale(self):
        root = ET.fromstring(read("sitemap.xml"))
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls = [loc.text for loc in root.findall("sm:url/sm:loc", ns)]
        self.assertEqual(urls.count(f"{ORIGIN}/verkehrsmittel"), 1)
        self.assertEqual(urls.count(f"{ORIGIN}/en/transportation"), 1)
        self.assertEqual(
            urls.index(f"{ORIGIN}/verkehrsmittel"), urls.index(f"{ORIGIN}/einsatzfahrzeuge") + 1)
        self.assertEqual(
            urls.index(f"{ORIGIN}/en/transportation"),
            urls.index(f"{ORIGIN}/en/emergency-vehicles") + 1)


class VerkehrsmittelEnglishBuildTests(unittest.TestCase):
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
        cls.de = (cls.root / "verkehrsmittel.html").read_text(encoding="utf-8")
        cls.en = (cls.root / "en" / "transportation.html").read_text(encoding="utf-8")

    def alternates(self, page):
        return re.findall(r"<link rel=\"alternate\" hreflang=\"([^\"]+)\" href=\"([^\"]+)\">", page)

    def test_hreflang_set_is_identical_and_reciprocal_in_both_locales(self):
        expected = [("de", f"{ORIGIN}/verkehrsmittel"),
                    ("en", f"{ORIGIN}/en/transportation"),
                    ("x-default", f"{ORIGIN}/verkehrsmittel")]
        self.assertEqual(self.alternates(self.de), expected)
        self.assertEqual(self.alternates(self.en), expected)

    def test_english_page_is_fully_localised(self):
        self.assertIn("<html lang=\"en\">", self.en)
        self.assertIn(
            "<title>Free printable transportation coloring pages | Ausmalwiese</title>",
            self.en)
        self.assertIn(
            f"<link rel=\"canonical\" href=\"{ORIGIN}/en/transportation\">", self.en)
        self.assertIn(
            "<h1 id=\"category-title\">Free printable transportation coloring pages</h1>",
            self.en)
        self.assertIn("Transportation coloring pages for kids: Discover a steam locomotive with carriages, a hot air balloon with a basket",
                      self.en)
        self.assertIn("On the move by land, water and air", self.en)
        self.assertIn("Whether on the road, on the water or high up in the air", self.en)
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
             ("Vehicles", f"{ORIGIN}/en/vehicles"),
             ("Transportation", f"{ORIGIN}/en/transportation")])


if __name__ == "__main__":
    unittest.main()
