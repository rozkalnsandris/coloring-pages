"""Offline contract for the dedicated /fasching topic landing page.

Fasching was one of the eight topics without SEO copy: the production
builder (preview/lib/seo.ts) reads the German copy from this root landing
page and the English copy from tools/en.json, so both sources are pinned
here - title, H1, description, hero intro and the guide section.
"""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://ausmalwiese.de"
TITLE = "Kostenlose Fasching-Ausmalbilder zum Ausdrucken"
DESCRIPTION = ("Kostenlose Fasching-Ausmalbilder für Kinder: Clown, Prinzessin, Pirat, "
               "Cowboy und weitere Kostüm-Motive entdecken und direkt auf A4 ausdrucken.")
INTRO = ("Fasching-Ausmalbilder für Kinder: Entdecke einen jonglierenden Clown, ein Mädchen "
         "als Prinzessin, einen Jungen als Cowboy, ein Kind im Piratenkostüm, ein Kind im "
         "Bienenkostüm und ein Kind mit Faschingsmaske. Wähle ein Motiv aus und drucke es "
         "kostenlos auf A4 aus.")
GUIDE_H2 = "Verkleiden und feiern: Faschingsmotive für kleine Narren"
SEED_IDS = ("5474411", "7344633", "8628715", "6960823", "3594629", "4977674")


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class FaschingLandingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = read("fasching.html")
        cls.en = json.loads(read("tools/en.json"))

    def test_unique_metadata_and_exact_self_canonical(self):
        self.assertIn(f"<title>{TITLE} | Ausmalwiese</title>", self.page)
        self.assertEqual(
            self.page.count(f'<link rel="canonical" href="{ORIGIN}/fasching">'), 1)
        self.assertIn(f'<h1 id="category-title">{TITLE}</h1>', self.page)
        self.assertIn(f'<meta name="description" content="{DESCRIPTION}">', self.page)
        self.assertIn(f'<meta property="og:description" content="{DESCRIPTION}">', self.page)
        self.assertIn(f'<meta property="og:url" content="{ORIGIN}/fasching">', self.page)
        self.assertIn(
            f'<meta property="og:image" content="{ORIGIN}/assets/fasching-topic-hero.webp">',
            self.page)
        self.assertNotIn('content="noindex"', self.page)
        self.assertIn('data-topic-page="fasching"', self.page)

    def test_intro_and_guide_copy_present(self):
        self.assertIn(INTRO, self.page)
        self.assertIn(f'<h2 id="fasching-guide-title">{GUIDE_H2}</h2>', self.page)
        self.assertIn("Beim Fasching darf jeder jemand anders sein", self.page)

    def test_seed_cards_are_the_six_fasching_activities(self):
        gallery = re.search(
            r'<div class="gallery" data-topic-gallery aria-live="polite">(.*?)</div>',
            self.page, re.S).group(1)
        for seed in SEED_IDS:
            self.assertIn(f'href="/detail?id={seed}"', gallery)

    def test_english_copy_covers_every_seo_string(self):
        # preview/lib/seo.ts translate() needs the full title, H1, description,
        # intro, guide heading and every guide paragraph in tools/en.json.
        guide = re.search(
            r'<section class="category-more" aria-labelledby="fasching-guide-title">(.*?)</section>',
            self.page, re.S).group(1)
        strings = [f"{TITLE} | Ausmalwiese", TITLE, DESCRIPTION, INTRO, GUIDE_H2]
        strings += re.findall(r"<p[^>]*>(.*?)</p>", guide, re.S)
        for text in strings:
            self.assertIn(text, self.en, text[:60])
            self.assertTrue(self.en[text].strip(), text[:60])
        self.assertEqual(
            self.en[f"{TITLE} | Ausmalwiese"],
            "Free printable carnival coloring pages | Ausmalwiese")


if __name__ == "__main__":
    unittest.main()
