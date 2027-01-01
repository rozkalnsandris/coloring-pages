"""Offline contract for the seven topic landing pages added in 2027-01.

Silvester, Muttertag, Farben, Lebensräume, Alltag, Tierwissen and Kirche
were the last registry topics without SEO copy: the production builder
(preview/lib/seo.ts) reads the German copy from these root landing pages
and the English copy from tools/en.json, so both sources are pinned here -
title, H1, description, hero intro and the guide section.

Muttertag is the only one of the seven with owner-approved Hero art in
metadata/landing-hero.v1.json, so it is also registered in the landing
generators (see the #584/#590 suites). The other six carry no art block:
their copy pages follow the same editorial pattern without inventing an
unapproved image or manifest record.
"""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://ausmalwiese.de"

TOPICS = {
    "silvester": dict(
        title="Kostenlose Silvester-Ausmalbilder zum Ausdrucken",
        description=("Kostenlose Silvester-Ausmalbilder für Kinder: Feuerwerk, Raketen, "
                     "Wunderkerzen, Partyhüte und Glücksbringer entdecken und direkt "
                     "auf A4 ausdrucken."),
        intro=("Silvester-Ausmalbilder für Kinder: Entdecke ein großes Feuerwerk am "
               "Himmel, Raketen und Wunderkerzen, einen Fuchs mit Partyhut, die Uhr "
               "kurz vor Mitternacht und Glücksbringer wie das Glücksschwein mit "
               "Kleeblatt. Wähle ein Motiv aus und drucke es kostenlos auf A4 aus."),
        guide_h2="Mit Feuerwerk und Glücksbringern ins neue Jahr",
        guide_start="Silvester ist für Kinder ein langes, aufregendes Warten",
        seeds=("1826504", "5812996", "0512223", "3237432", "1472650", "4420511"),
        en_title="Free printable New Year's Eve coloring pages",
        art=None,
    ),
    "muttertag": dict(
        title="Kostenlose Muttertag-Ausmalbilder zum Ausdrucken",
        description=("Kostenlose Ausmalbilder zum Muttertag für Kinder: großes Herz, "
                     "Blumenstrauß und Geschenk für Mama entdecken, liebevoll ausmalen "
                     "und direkt auf A4 ausdrucken."),
        intro=("Ausmalbilder zum Muttertag für Kinder: Entdecke ein Kind mit einem "
               "großen Herz für Mama, ein Mädchen mit einem bunten Blumenstrauß und "
               "ein Geschenk mit Schleife. Wähle ein Motiv aus, male es aus und "
               "drucke es kostenlos auf A4 aus."),
        guide_h2="Eine selbst ausgemalte Überraschung für Mama",
        guide_start="Selbst gemacht schlägt alles Gekaufte",
        seeds=("9626268", "8228449", "4641169"),
        en_title="Free printable Mother's Day coloring pages",
        art="/assets/muttertag-topic-hero.webp",
    ),
    "farben": dict(
        title="Kostenlose Farben-Ausmalbilder zum Ausdrucken",
        description=("Farben lernen mit Ausmalbildern für Kinder: Wasserfarbkasten, "
                     "Buntstifte, Farbpalette und ein Farben-Zuordnen-Arbeitsblatt "
                     "– kostenlos auf A4 ausdrucken."),
        intro=("Farben-Ausmalbilder für Kinder: Entdecke einen Wasserfarbkasten mit "
               "Pinsel, Buntstifte im Becher und eine Farbpalette mit Pinsel – und "
               "ordne auf dem Arbeitsblatt jedem Gegenstand die passende Farbe zu. "
               "Wähle ein Motiv aus und drucke es kostenlos auf A4 aus."),
        guide_h2="Farben entdecken: malen, benennen, zuordnen",
        guide_start="Wer ausmalt, lernt die Farben fast von allein",
        seeds=("6736619", "3414130", "9232694", "farben-zuordnen-001"),
        en_title="Free printable colors coloring pages",
        art=None,
    ),
    "lebensraeume": dict(
        title="Kostenlose Lebensräume-Ausmalbilder zum Ausdrucken",
        description=("Ausmalbilder zu den Lebensräumen der Tiere für Kinder: Frosch am "
                     "Teich, Igel im Laubhaufen, Specht am Baum, Maulwurf und "
                     "Zuordnungs-Arbeitsblätter – kostenlos auf A4 ausdrucken."),
        intro=("Lebensräume-Ausmalbilder für Kinder: Entdecke einen Frosch auf dem "
               "Seerosenblatt, einen Igel im Laubhaufen, einen Specht am Baumstamm, "
               "einen Maulwurf auf seinem Erdhügel und einen Wasserfall zwischen "
               "Felsen. Wähle ein Motiv aus und drucke es kostenlos auf A4 aus."),
        guide_h2="Wo wohnt der Igel? Lebensräume der Tiere entdecken",
        guide_start="Jedes Tier hat sein eigenes Zuhause",
        seeds=("0009727", "0641721", "8274365", "0356110", "0334442",
               "tiere-lebensraeume-zuordnen-001"),
        en_title="Free printable animal habitats coloring pages",
        art=None,
    ),
    "alltag": dict(
        title="Kostenlose Alltag-Ausmalbilder zum Ausdrucken",
        description=("Ausmalbilder zum Alltag für Kinder: Zähneputzen, Händewaschen, "
                     "Tisch decken, Wäsche aufhängen, Schuhe binden und Fegen "
                     "– kostenlos auf A4 ausdrucken."),
        intro=("Alltags-Ausmalbilder für Kinder: Entdecke Kinder beim Zähneputzen und "
               "Händewaschen, beim Tischdecken, Wäscheaufhängen, Schuhebinden und "
               "Fegen. Wähle ein Motiv aus und drucke es kostenlos auf A4 aus."),
        guide_h2="Kleine Helfer: den Alltag ausmalen und nachmachen",
        guide_start="Was Kinder auf diesen Bildern sehen, kennen sie aus ihrem eigenen Tag",
        seeds=("5568381", "2505624", "2640377", "8151298", "9865385", "7518379"),
        en_title="Free printable everyday life coloring pages",
        art=None,
    ),
    "tierwissen": dict(
        title="Kostenlose Tierwissen-Ausmalbilder zum Ausdrucken",
        description=("Tierwissen-Ausmalbilder für Kinder: Biber, Luchs, Chamäleon, "
                     "Ameise und Erdmännchen entdecken und auf Arbeitsblättern jedem "
                     "Tier sein Futter zuordnen – kostenlos auf A4."),
        intro=("Tierwissen-Ausmalbilder für Kinder: Entdecke einen Biber an seinem "
               "Damm, einen Luchs mit Ohrbüscheln, ein Chamäleon auf einem Ast, eine "
               "Ameise mit einem Blatt und ein Erdmännchen auf seinem Hügel. Wähle "
               "ein Motiv aus und drucke es kostenlos auf A4 aus."),
        guide_h2="Was frisst der Biber? Tierwissen für kleine Forscher",
        guide_start="Hinter jedem Tier steckt eine spannende Geschichte",
        seeds=("5260682", "5547159", "3388074", "9080390", "5105485",
               "tiere-futter-zuordnen-001"),
        en_title="Free printable animal facts coloring pages",
        art=None,
    ),
    "kirche": dict(
        title="Kostenlose Kirche-Ausmalbilder zum Ausdrucken",
        description=("Ausmalbilder zum Thema Kirche für Kinder: Kirchturm mit Glocke, "
                     "buntes Kirchenfenster, Kirche und Taube mit Olivenzweig "
                     "– kostenlos auf A4 ausdrucken."),
        intro=("Kirche-Ausmalbilder für Kinder: Entdecke einen Kirchturm mit Glocke, "
               "ein buntes Kirchenfenster, eine kleine Kirche und eine Taube mit "
               "Olivenzweig. Wähle ein Motiv aus und drucke es kostenlos auf A4 aus."),
        guide_h2="Kirchturm, Glocken und bunte Fenster entdecken",
        guide_start="Eine Kirche hat viel zu entdecken",
        seeds=("4830124", "3892810", "4683994", "0370030"),
        en_title="Free printable church coloring pages",
        art=None,
    ),
}


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class TopicLanding2027Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.en = json.loads(read("tools/en.json"))
        cls.pages = {slug: read(slug + ".html") for slug in TOPICS}

    def test_unique_metadata_and_exact_self_canonical(self):
        for slug, spec in TOPICS.items():
            with self.subTest(slug=slug):
                page = self.pages[slug]
                self.assertIn(f"<title>{spec['title']} | Ausmalwiese</title>", page)
                self.assertEqual(
                    page.count(f'<link rel="canonical" href="{ORIGIN}/{slug}">'), 1)
                self.assertIn(f'<h1 id="category-title">{spec["title"]}</h1>', page)
                self.assertIn(
                    f'<meta name="description" content="{spec["description"]}">', page)
                self.assertIn(
                    f'<meta property="og:description" content="{spec["description"]}">',
                    page)
                self.assertIn(f'<meta property="og:url" content="{ORIGIN}/{slug}">', page)
                self.assertNotIn('content="noindex"', page)
                self.assertIn(f'data-topic-page="{slug}"', page)
                if spec["art"]:
                    self.assertIn(
                        f'<meta property="og:image" content="{ORIGIN}{spec["art"]}">',
                        page)
                else:
                    # No approved art exists for these six topics: the copy
                    # page must not invent an image or an empty art block.
                    self.assertNotIn("og:image", page)
                    self.assertNotIn("topic-landing-art", page)

    def test_intro_and_guide_copy_present(self):
        for slug, spec in TOPICS.items():
            with self.subTest(slug=slug):
                page = self.pages[slug]
                self.assertIn(spec["intro"], page)
                self.assertIn(f'<h2 id="{slug}-guide-title">{spec["guide_h2"]}</h2>', page)
                self.assertIn(spec["guide_start"], page)

    def test_seed_cards_are_real_topic_activities(self):
        for slug, spec in TOPICS.items():
            with self.subTest(slug=slug):
                gallery = re.search(
                    r'<div class="gallery" data-topic-gallery aria-live="polite">(.*?)</div>',
                    self.pages[slug], re.S).group(1)
                for seed in spec["seeds"]:
                    self.assertIn(f'href="/detail?id={seed}"', gallery)

    def test_english_copy_covers_every_seo_string(self):
        # preview/lib/seo.ts translate() needs the full title, H1, description,
        # intro, guide heading and every guide paragraph in tools/en.json.
        for slug, spec in TOPICS.items():
            with self.subTest(slug=slug):
                guide = re.search(
                    r'<section class="category-more" aria-labelledby="'
                    + slug + r'-guide-title">(.*?)</section>',
                    self.pages[slug], re.S).group(1)
                strings = [f"{spec['title']} | Ausmalwiese", spec["title"],
                           spec["description"], spec["intro"], spec["guide_h2"]]
                strings += re.findall(r"<p[^>]*>(.*?)</p>", guide, re.S)
                for text in strings:
                    self.assertIn(text, self.en, text[:60])
                    self.assertTrue(self.en[text].strip(), text[:60])
                self.assertEqual(
                    self.en[f"{spec['title']} | Ausmalwiese"],
                    spec["en_title"] + " | Ausmalwiese")


if __name__ == "__main__":
    unittest.main()
