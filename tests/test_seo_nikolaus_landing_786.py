"""Offline contract for the dedicated /nikolaus topic landing page (#786)."""

import json
import re
import shutil
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://ausmalwiese.de"
SEED_IDS = ("2637436", "8817599", "8453711")
DESCRIPTION = ("Kostenlose Nikolaus-Ausmalbilder für Kinder: Nikolaus und Nikolausstiefel entdecken und direkt auf A4 ausdrucken.")
INTRO = ("Nikolaus-Ausmalbilder für Kinder: Entdecke den Nikolaus mit seinem großen Geschenkesack, einen prall gefüllten Nikolausstiefel und ein Kind mit Nikolausstiefel. Wähle ein Motiv aus und drucke es kostenlos auf A4 aus.")


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class NikolausLandingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = read("nikolaus.html")
        cls.weihnachten = read("weihnachten.html")

    def initial_gallery(self):
        match = re.search(
            r"<div class=\"gallery\" data-topic-gallery aria-live=\"polite\">(.*?)</div>",
            self.page, re.S)
        self.assertIsNotNone(match)
        return match.group(1)

    def test_unique_metadata_and_exact_self_canonical(self):
        self.assertIn(
            "<title>Kostenlose Nikolaus-Ausmalbilder zum Ausdrucken | Ausmalwiese</title>",
            self.page)
        self.assertEqual(
            self.page.count(f"<link rel=\"canonical\" href=\"{ORIGIN}/nikolaus\">"), 1)
        self.assertIn(
            "<h1 id=\"category-title\">Kostenlose Nikolaus-Ausmalbilder zum Ausdrucken</h1>",
            self.page)
        self.assertIn(f"<meta name=\"description\" content=\"{DESCRIPTION}\">", self.page)
        self.assertIn(f"<meta property=\"og:description\" content=\"{DESCRIPTION}\">", self.page)
        self.assertIn(f"<meta property=\"og:url\" content=\"{ORIGIN}/nikolaus\">", self.page)
        self.assertIn(
            f"<meta property=\"og:image\" content=\"{ORIGIN}/assets/nikolaus-topic-hero.webp\">",
            self.page)
        self.assertNotIn("content=\"noindex\"", self.page)
        self.assertIn("data-topic-page=\"nikolaus\"", self.page)

    def test_unique_copy_is_not_weihnachten_text_with_swapped_noun(self):
        self.assertIn(INTRO, self.page)
        self.assertIn("Am 6. Dezember kommt der Nikolaus", self.page)
        self.assertIn("Am Abend des 5. Dezember stellen Kinder ihre geputzten Stiefel", self.page)
        sibling_intro = re.search(
            r"<div class=\"category-hero-copy[^\"]*\">.*?<p>(.*?)</p>",
            self.weihnachten, re.S).group(1)
        self.assertNotEqual(INTRO, sibling_intro)
        self.assertNotIn("Weihnachtsmann", self.page)
        self.assertNotIn("Verkehrsmittel", self.page)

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
             ("Jahreszeiten & Feste", f"{ORIGIN}/jahreszeiten"),
             ("Nikolaus", f"{ORIGIN}/nikolaus")])
        self.assertIn(
            "<ol><li><a href=\"/\">Startseite</a></li>"
            "<li><a href=\"/jahreszeiten\">Jahreszeiten &amp; Feste</a></li>"
            "<li><span aria-current=\"page\">Nikolaus</span></li></ol>",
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
        self.assertIn("nikolaus: \"/nikolaus\"", read("js/category-topic-discovery.js"))
        for script in ("js/app.js", "js/topic-landing.js"):
            source = read(script)
            self.assertIn("nikolaus: \"/nikolaus\"", source)
            self.assertIn("TOPIC_LANDING_ROUTES", source)
        index = read("index.html")
        self.assertIn("data-static-topic=\"nikolaus\"", index)
        self.assertIn("href=\"/nikolaus\"", index)
        for page in (index, self.page):
            self.assertNotIn("topic=nikolaus", page)
            self.assertNotIn("?topic=nikolaus", page)

    def test_container_and_clean_route_include_nikolaus(self):
        self.assertIn("nikolaus.html", read("Dockerfile"))
        nginx = read("deploy/nginx.conf")
        self.assertIn("wetter|einsatzfahrzeuge|verkehrsmittel|nikolaus", nginx)
        self.assertEqual(nginx.count("wetter|einsatzfahrzeuge|verkehrsmittel|nikolaus"), 2)
        self.assertIn("weather|emergency-vehicles|transportation|st-nicholas-day", nginx)
        self.assertIn("\"/en/nikolaus\" \"/en/st-nicholas-day\";", nginx)

    def test_sitemap_includes_nikolaus_once_per_locale(self):
        root = ET.fromstring(read("sitemap.xml"))
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls = [loc.text for loc in root.findall("sm:url/sm:loc", ns)]
        self.assertEqual(urls.count(f"{ORIGIN}/nikolaus"), 1)
        self.assertEqual(urls.count(f"{ORIGIN}/en/st-nicholas-day"), 1)
        self.assertEqual(
            urls.index(f"{ORIGIN}/nikolaus"), urls.index(f"{ORIGIN}/verkehrsmittel") + 1)
        self.assertEqual(
            urls.index(f"{ORIGIN}/en/st-nicholas-day"),
            urls.index(f"{ORIGIN}/en/transportation") + 1)


class NikolausEnglishBuildTests(unittest.TestCase):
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
        cls.de = (cls.root / "nikolaus.html").read_text(encoding="utf-8")
        cls.en = (cls.root / "en" / "st-nicholas-day.html").read_text(encoding="utf-8")

    def alternates(self, page):
        return re.findall(r"<link rel=\"alternate\" hreflang=\"([^\"]+)\" href=\"([^\"]+)\">", page)

    def test_hreflang_set_is_identical_and_reciprocal_in_both_locales(self):
        expected = [("de", f"{ORIGIN}/nikolaus"),
                    ("en", f"{ORIGIN}/en/st-nicholas-day"),
                    ("x-default", f"{ORIGIN}/nikolaus")]
        self.assertEqual(self.alternates(self.de), expected)
        self.assertEqual(self.alternates(self.en), expected)

    def test_english_page_is_fully_localised(self):
        self.assertIn("<html lang=\"en\">", self.en)
        self.assertIn(
            "<title>Free printable St. Nicholas coloring pages | Ausmalwiese</title>",
            self.en)
        self.assertIn(
            f"<link rel=\"canonical\" href=\"{ORIGIN}/en/st-nicholas-day\">", self.en)
        self.assertIn(
            "<h1 id=\"category-title\">Free printable St. Nicholas coloring pages</h1>",
            self.en)
        self.assertIn("St. Nicholas coloring pages for kids: Discover St. Nicholas with his big sack of gifts, a brimming St. Nicholas boot",
                      self.en)
        self.assertIn("St. Nicholas comes on 6 December", self.en)
        self.assertIn("On the evening of 5 December, children put their polished boots", self.en)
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
             ("Seasons & holidays", f"{ORIGIN}/en/seasons"),
             ("St. Nicholas Day", f"{ORIGIN}/en/st-nicholas-day")])


if __name__ == "__main__":
    unittest.main()
