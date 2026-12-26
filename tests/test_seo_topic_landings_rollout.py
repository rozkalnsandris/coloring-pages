"""Offline contract for the dedicated topic landing pages rollout (#709).

Generalised from tests/test_seo_halloween_landing_707.py: every topic that
already had an approved hero gets the same indexed DE+EN landing page.
"""

import json
import re
import shutil
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://ausmalwiese.de"

import sys
sys.path.insert(0, str(ROOT / "tools"))
from build_english import EN_PATHS  # noqa: E402
LANDINGS = {'weihnachten': {'label': 'Weihnachten', 'label_en': 'Christmas', 'desc': 'Kostenlose Weihnachten-Ausmalbilder für Kinder: Weihnachtsmann, Christbaum, Lebkuchen und weitere festliche Motive entdecken und direkt auf A4 ausdrucken.', 'intro': 'Weihnachten-Ausmalbilder für Kinder: Entdecke den Weihnachtsmann, geschmückte Christbäume, Lebkuchenhäuser, Rentiere und viele weitere festliche Motive. Ob als Zeitvertreib im Advent, als selbst gemachte Weihnachtskarte oder als Dekoration fürs Fenster – wähle ein Motiv aus und drucke es kostenlos auf A4 aus.', 'guide_h2': 'Festliche Motive für die ganze Adventszeit', 'ancestors': [('/', 'Startseite'), ('/jahreszeiten', 'Jahreszeiten & Feste')], 'seeds': ['5521980', '5998187', '4698304', '7827591', '6980184', '2179251'], 'en_h1': 'Free printable Christmas coloring pages', 'en_intro_start': 'Christmas coloring pages for kids: Discover Santa Claus, dec', 'en_guide_h2': 'Festive designs for the whole Advent season'}, 'winter': {'label': 'Winter', 'label_en': 'Winter', 'desc': 'Kostenlose Winter-Ausmalbilder für Kinder: Schneemann, Schneeflocken, Iglu und weitere winterliche Motive entdecken und direkt auf A4 ausdrucken.', 'intro': 'Winter-Ausmalbilder für Kinder: Entdecke fröhliche Schneemänner, glitzernde Eiskristalle, ein Iglu unter dem Nordlicht und Tiere im Schnee. Wenn es draußen kalt ist, wird es drinnen kreativ – wähle ein Motiv aus, öffne die Vorschau und drucke die Malvorlage kostenlos auf A4 aus.', 'guide_h2': 'Kreative Ideen für kalte Wintertage', 'ancestors': [('/', 'Startseite'), ('/jahreszeiten', 'Jahreszeiten & Feste')], 'seeds': ['7827591', '7531196', '3613103', '8501349', '2420118', '3045985'], 'en_h1': 'Free printable winter coloring pages', 'en_intro_start': 'Winter coloring pages for kids: Discover happy snowmen, glit', 'en_guide_h2': 'Creative ideas for cold winter days'}, 'advent': {'label': 'Advent', 'label_en': 'Advent', 'desc': 'Kostenlose Advent-Ausmalbilder für Kinder: Adventskranz, Adventskalender und Kerzen – festliche Motive entdecken und direkt auf A4 ausdrucken.', 'intro': 'Advent-Ausmalbilder für Kinder: Entdecke einen Adventskranz mit vier Kerzen, einen Adventskalender mit vielen Türchen und ein Kind mit Adventskerze. Die kurzen Tage bis Weihnachten werden mit jedem ausgemalten Bild bunter – wähle ein Motiv aus und drucke es kostenlos auf A4 aus.', 'guide_h2': 'Vorfreude ausmalen: Motive für die Adventszeit', 'ancestors': [('/', 'Startseite'), ('/jahreszeiten', 'Jahreszeiten & Feste')], 'seeds': ['3357858', '7046194', '7690455'], 'en_h1': 'Free printable Advent coloring pages', 'en_intro_start': 'Advent coloring pages for kids: Discover an Advent wreath wi', 'en_guide_h2': 'Coloring the anticipation: designs for the Advent season'}, 'sommer': {'label': 'Sommer', 'label_en': 'Summer', 'desc': 'Kostenlose Sommer-Ausmalbilder für Kinder: Strandkorb, Sandburg und sonnige Motive entdecken und direkt auf A4 ausdrucken.', 'intro': 'Sommer-Ausmalbilder für Kinder: Entdecke einen Strandkorb am Meer, Kinder, die eine große Sandburg bauen, und die Monatsbilder für Juni, Juli und August. Für Ferientage zu Hause oder unterwegs – wähle ein Motiv aus und drucke die Malvorlage kostenlos auf A4 aus.', 'guide_h2': 'Ferienzeit ist Malzeit: Sommer-Motive für Kinder', 'ancestors': [('/', 'Startseite'), ('/jahreszeiten', 'Jahreszeiten & Feste')], 'seeds': ['1819494', '7193517', '9358893', '7939372', '6919185'], 'en_h1': 'Free printable summer coloring pages', 'en_intro_start': 'Summer coloring pages for kids: Discover a hooded beach chai', 'en_guide_h2': 'Holiday time is coloring time: summer designs for kids'}, 'fruehling': {'label': 'Frühling', 'label_en': 'Spring', 'desc': 'Kostenlose Frühling-Ausmalbilder für Kinder: Monatsbilder für März, April und Mai mit Blumen und Frühlingsmotiven entdecken und direkt auf A4 ausdrucken.', 'intro': 'Frühling-Ausmalbilder für Kinder: Entdecke die Monatsbilder für März, April und Mai – mit ersten Blumen, frischem Grün und allem, was den Frühling bunt macht. Wähle ein Motiv aus, öffne die Vorschau und drucke die Malvorlage kostenlos auf A4 aus, wenn die Natur draußen wieder erwacht.', 'guide_h2': 'Der Frühling wird bunt: Malideen für März bis Mai', 'ancestors': [('/', 'Startseite'), ('/jahreszeiten', 'Jahreszeiten & Feste')], 'seeds': ['4964754', '3594843', '6633930'], 'en_h1': 'Free printable spring coloring pages', 'en_intro_start': 'Spring coloring pages for kids: Discover the monthly picture', 'en_guide_h2': 'Spring turns colorful: coloring ideas from March to May'}, 'ostern': {'label': 'Ostern', 'label_en': 'Easter', 'desc': 'Kostenlose Ostern-Ausmalbilder für Kinder: Osterkorb, Ostereier und Frühlingsmotive entdecken und direkt auf A4 ausdrucken.', 'intro': 'Ostern-Ausmalbilder für Kinder: Entdecke einen Osterkorb voller bunter Eier und das April-Monatsbild mit Frühlingsmotiven. Ob als Vorbereitung auf die Ostereier-Suche oder als selbst gemachte Osterkarte – wähle ein Motiv aus und drucke die Malvorlage kostenlos auf A4 aus.', 'guide_h2': 'Bunte Ostereier: Malideen für das Osterfest', 'ancestors': [('/', 'Startseite'), ('/jahreszeiten', 'Jahreszeiten & Feste')], 'seeds': ['9507254', '3594843'], 'en_h1': 'Free printable Easter coloring pages', 'en_intro_start': 'Easter coloring pages for kids: Discover an Easter basket fu', 'en_guide_h2': 'Colorful Easter eggs: coloring ideas for Easter'}, 'blumen': {'label': 'Blumen', 'label_en': 'Flowers', 'desc': 'Kostenlose Blumen-Ausmalbilder für Kinder: Sonnenblume, Tulpe, Rose und viele weitere Blüten entdecken und direkt auf A4 ausdrucken.', 'intro': 'Blumen-Ausmalbilder für Kinder: Entdecke Sonnenblumen, Tulpen, Rosen, Lilien und viele weitere Blüten – von der einzelnen Blume bis zum Blumenkorb. Jede Blüte darf in deinen Lieblingsfarben leuchten: Wähle ein Motiv aus und drucke die Malvorlage kostenlos auf A4 aus.', 'guide_h2': 'Ein Garten aus Papier: Blumen für kleine Künstler', 'ancestors': [('/', 'Startseite'), ('/essen-natur', 'Essen & Natur')], 'seeds': ['1385096', '2612596', '5842137', '3601469', '7969932', '4654399'], 'en_h1': 'Free printable flower coloring pages', 'en_intro_start': 'Flower coloring pages for kids: Discover sunflowers, tulips,', 'en_guide_h2': 'A garden made of paper: flowers for little artists'}, 'sport': {'label': 'Sport', 'label_en': 'Sports', 'desc': 'Kostenlose Sport-Ausmalbilder für Kinder: Fußball, Eishockey, Skateboard und weitere Sportmotive entdecken und direkt auf A4 ausdrucken.', 'intro': 'Sport-Ausmalbilder für Kinder: Entdecke Fußballspieler in Aktion, Eishockeyspieler auf dem Eis, ein Einhorn auf dem Skateboard und Kinder beim Ballspielen. Für alle, die Bewegung lieben – wähle ein Motiv aus und drucke die Malvorlage kostenlos auf A4 aus.', 'guide_h2': 'Action auf Papier: Sport-Motive für jeden Geschmack', 'ancestors': [('/', 'Startseite'), ('/lernen', 'Lernen')], 'seeds': ['2023470', '8511965', '8193237', '1115159', '6438520', '3024569'], 'en_h1': 'Free printable sports coloring pages', 'en_intro_start': 'Sports coloring pages for kids: Discover soccer players in a', 'en_guide_h2': 'Action on paper: sports designs for every taste'}, 'einhoerner': {'label': 'Einhörner', 'label_en': 'Unicorns', 'desc': 'Kostenlose Einhörner-Ausmalbilder für Kinder: Einhörner als Ballerina, Superheld, Bäcker und viele weitere Motive entdecken und direkt auf A4 ausdrucken.', 'intro': 'Einhörner-Ausmalbilder für Kinder: Entdecke Einhörner in vielen Rollen – als Ballerina, Superheld, Detektiv, Bäcker oder Feuerwehrmann. Dazu kommen ein Einhorn mit Gitarre, eines auf dem Skateboard und eines mit Eis: Wähle dein Lieblingsmotiv und drucke es kostenlos auf A4 aus.', 'guide_h2': 'Zauberhafte Einhörner in allen Farben des Regenbogens', 'ancestors': [('/', 'Startseite'), ('/figuren', 'Figuren & Helden')], 'seeds': ['6668117', '7467830', '1312713', '8439121', '3341259', '9796210'], 'en_h1': 'Free printable unicorn coloring pages', 'en_intro_start': 'Unicorn coloring pages for kids: Discover unicorns in many r', 'en_guide_h2': 'Magical unicorns in all the colors of the rainbow'}, 'dinosaurier': {'label': 'Dinosaurier', 'label_en': 'Dinosaurs', 'desc': 'Kostenlose Dinosaurier-Ausmalbilder für Kinder: T-Rex, Triceratops, Stegosaurus und weitere Dinos entdecken und direkt auf A4 ausdrucken.', 'intro': 'Dinosaurier-Ausmalbilder für Kinder: Entdecke fröhliche Dinos vom T-Rex über Triceratops und Stegosaurus bis zum Langhals-Dinosaurier – dazu ein Dino-Baby, das gerade aus dem Ei schlüpft. Wähle ein Motiv aus, öffne die Vorschau und drucke die Malvorlage kostenlos auf A4 aus.', 'guide_h2': 'Freundliche Dinos für kleine Forscher', 'ancestors': [('/', 'Startseite'), ('/tiere', 'Tiere')], 'seeds': ['9275709', '5184307', '9386972', '1925919', '7016404', '3706403'], 'en_h1': 'Free printable dinosaur coloring pages', 'en_intro_start': 'Dinosaur coloring pages for kids: Discover happy dinosaurs f', 'en_guide_h2': 'Friendly dinosaurs for little explorers'}, 'bauernhof': {'label': 'Bauernhof', 'label_en': 'Farm', 'desc': 'Kostenlose Bauernhof-Ausmalbilder für Kinder: Traktor, Kuh, Schwein, Pferd und viele weitere Hoftiere entdecken und direkt auf A4 ausdrucken.', 'intro': 'Bauernhof-Ausmalbilder für Kinder: Entdecke die Schweinefamilie, einen fröhlichen Traktor, Kuh, Pferd, Schaf, Ziege und viele weitere Tiere vom Hof. Wie auf einem echten Bauernhof ist hier immer etwas los – wähle ein Motiv aus und drucke es kostenlos auf A4 aus.', 'guide_h2': 'Ein Tag auf dem Bauernhof: Tiere und Traktoren', 'ancestors': [('/', 'Startseite'), ('/tiere', 'Tiere')], 'seeds': ['7893565', '3401749', '5098186', '7096216', '0224580', '1971908'], 'en_h1': 'Free printable farm coloring pages', 'en_intro_start': 'Farm coloring pages for kids: Discover the pig family, a hap', 'en_guide_h2': 'A day on the farm: animals and tractors'}, 'obst': {'label': 'Obst', 'label_en': 'Fruit', 'desc': 'Kostenlose Obst-Ausmalbilder für Kinder: Apfel, Banane, Erdbeere, Ananas und weitere Früchte entdecken und direkt auf A4 ausdrucken.', 'intro': 'Obst-Ausmalbilder für Kinder: Entdecke Apfel, Birne, Banane, Erdbeeren, Trauben und eine Ananas – dazu eine Obstschale voller Früchte und einen Apfelbaum mit Leiter. Jede Frucht bekommt ihre eigenen Farben: Wähle ein Motiv aus und drucke es kostenlos auf A4 aus.', 'guide_h2': 'Lecker und gesund: Früchte zum Ausmalen', 'ancestors': [('/', 'Startseite'), ('/essen-natur', 'Essen & Natur')], 'seeds': ['0599772', '8631525', '9768700', '9066429', '7301481', '2162663'], 'en_h1': 'Free printable fruit coloring pages', 'en_intro_start': 'Fruit coloring pages for kids: Discover apple, pear, banana,', 'en_guide_h2': 'Tasty and healthy: fruit to color in'}, 'gemuese': {'label': 'Gemüse', 'label_en': 'Vegetables', 'desc': 'Kostenlose Gemüse-Ausmalbilder für Kinder: Karotte, Tomate, Brokkoli, Gurke und weitere Gemüsemotive entdecken und direkt auf A4 ausdrucken.', 'intro': 'Gemüse-Ausmalbilder für Kinder: Entdecke Karotten, Tomaten, Brokkoli, Gurken und Paprika – dazu einen Gemüsekorb und einen Kürbis zum Ausschneiden und Zusammensetzen. So macht Gemüse richtig Spaß: Wähle ein Motiv aus und drucke die Malvorlage kostenlos auf A4 aus.', 'guide_h2': 'Gemüse, das Kindern Spaß macht', 'ancestors': [('/', 'Startseite'), ('/essen-natur', 'Essen & Natur')], 'seeds': ['1487509', '8056052', '0633025', '6590269', '9392202', '3534071'], 'en_h1': 'Free printable vegetable coloring pages', 'en_intro_start': 'Vegetable coloring pages for kids: Discover carrots, tomatoe', 'en_guide_h2': 'Vegetables that are fun for kids'}, 'meerestiere': {'label': 'Meerestiere', 'label_en': 'Sea animals', 'desc': 'Kostenlose Meerestiere-Ausmalbilder für Kinder: Krake mit Zauberhut und fröhlicher Fisch – Motive aus der Unterwasserwelt entdecken und direkt auf A4 ausdrucken.', 'intro': 'Meerestiere-Ausmalbilder für Kinder: Entdecke eine Krake mit Zauberhut und einen fröhlichen Fisch aus der bunten Unterwasserwelt. Zwei Motive zum Eintauchen und Losmalen – wähle deinen Favoriten aus, öffne die Vorschau und drucke die Malvorlage kostenlos auf A4 aus.', 'guide_h2': 'Abtauchen und ausmalen: Spaß unter Wasser', 'ancestors': [('/', 'Startseite'), ('/tiere', 'Tiere')], 'seeds': ['9258104', '6573390'], 'en_h1': 'Free printable sea animal coloring pages', 'en_intro_start': 'Sea animal coloring pages for kids: Discover an octopus in a', 'en_guide_h2': 'Dive in and color: fun under water'}, 'weltraum': {'label': 'Weltraum', 'label_en': 'Space', 'desc': 'Kostenlose Weltraum-Ausmalbilder für Kinder: Einhorn im Weltraum mit Raketen, Planeten und Sternen entdecken und direkt auf A4 ausdrucken.', 'intro': 'Weltraum-Ausmalbilder für Kinder: Entdecke ein Einhorn, das als Astronaut durchs Weltall fliegt – zwischen Planeten, Sternen und Raketen. Ein Motiv für alle, die von den Sternen träumen: Öffne die Vorschau und drucke die Malvorlage kostenlos auf A4 aus.', 'guide_h2': 'Ein Einhorn fliegt ins All', 'ancestors': [('/', 'Startseite'), ('/lernen', 'Lernen')], 'seeds': ['9796210'], 'en_h1': 'Free printable space coloring pages', 'en_intro_start': 'Space coloring pages for kids: Discover a unicorn flying thr', 'en_guide_h2': 'A unicorn flies into space'}}
SITEMAP_DE = ['/', '/kita', '/tiere', '/fahrzeuge', '/alphabet', '/lernen', '/figuren', '/jahreszeiten', '/essen-natur', '/herbst', '/halloween', '/weihnachten', '/winter', '/advent', '/sommer', '/fruehling', '/ostern', '/blumen', '/sport', '/einhoerner', '/dinosaurier', '/bauernhof', '/obst', '/gemuese', '/meerestiere', '/weltraum', '/zahlen-lernen', '/wildtiere', '/buchstaben', '/sankt-martin', '/menschen', '/haustiere', '/blockwelt', '/berufe', '/ausschneiden', '/tanzen', '/autos', '/drachen', '/baufahrzeuge', '/deutschland', '/babys', '/maerchen', '/wetter', '/einsatzfahrzeuge', '/verkehrsmittel', '/nikolaus', '/kuchen-suesses', '/lesen', '/schulanfang', '/kalender.html']
PILOT_ROUTES = ['herbst', 'halloween', 'weihnachten', 'winter', 'advent', 'sommer', 'fruehling', 'ostern', 'blumen', 'sport', 'einhoerner', 'dinosaurier', 'bauernhof', 'obst', 'gemuese', 'meerestiere', 'weltraum', 'zahlen-lernen', 'wildtiere', 'buchstaben', 'sankt-martin', 'menschen', 'haustiere', 'blockwelt', 'berufe', 'ausschneiden', 'tanzen', 'autos', 'drachen', 'baufahrzeuge', 'deutschland', 'babys', 'maerchen', 'wetter', 'einsatzfahrzeuge', 'verkehrsmittel', 'nikolaus', 'kuchen-suesses', 'lesen', 'schulanfang']
ANC_EN = {'/jahreszeiten': 'Seasons & holidays', '/tiere': 'Animals', '/figuren': 'Characters & heroes', '/essen-natur': 'Food & nature', '/lernen': 'Learning'}


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class TopicLandingTests(unittest.TestCase):
    def page(self, slug):
        return read(slug + ".html")

    def test_unique_metadata_and_exact_self_canonical(self):
        for slug, spec in LANDINGS.items():
            with self.subTest(slug=slug):
                page = self.page(slug)
                title = f"Kostenlose {spec['label']}-Ausmalbilder zum Ausdrucken"
                self.assertIn(f"<title>{title} | Ausmalwiese</title>", page)
                self.assertEqual(
                    page.count(f'<link rel="canonical" href="{ORIGIN}/{slug}">'), 1)
                self.assertIn(f'<h1 id="category-title">{title}</h1>', page)
                self.assertIn(
                    f'<meta name="description" content="{spec["desc"]}">', page)
                self.assertIn(
                    f'<meta property="og:description" content="{spec["desc"]}">', page)
                self.assertIn(f'<meta property="og:url" content="{ORIGIN}/{slug}">', page)
                manifest = json.loads(read("metadata/landing-hero.v1.json"))
                hero = manifest["topics"][slug]["image"]
                self.assertIn(
                    f'<meta property="og:image" content="{ORIGIN}{hero}">', page)
                self.assertNotIn('content="noindex"', page)
                self.assertIn(f'data-topic-page="{slug}"', page)

    def test_unique_copy_is_not_a_swapped_template(self):
        intros = {}
        for slug, spec in LANDINGS.items():
            with self.subTest(slug=slug):
                page = self.page(slug)
                self.assertIn(spec["intro"], page)
                self.assertIn(spec["guide_h2"], page)
                intros[slug] = spec["intro"]
        self.assertEqual(len(set(intros.values())), len(intros))
        herbst = read("herbst.html")
        herbst_intro = re.search(
            r'<div class="category-hero-copy[^"]*">.*?<p>(.*?)</p>', herbst, re.S).group(1)
        for slug, intro in intros.items():
            self.assertNotEqual(intro, herbst_intro)

    def test_breadcrumb_json_ld_matches_visible_breadcrumb(self):
        for slug, spec in LANDINGS.items():
            with self.subTest(slug=slug):
                page = self.page(slug)
                match = re.search(
                    r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>',
                    page, re.S)
                self.assertIsNotNone(match)
                data = json.loads(match.group(1))
                self.assertEqual(data["@type"], "BreadcrumbList")
                items = data["itemListElement"]
                expected = [("Startseite", ORIGIN + "/")]
                for href, label in spec["ancestors"][1:]:
                    expected.append((label, ORIGIN + href))
                expected.append((spec["label"], f"{ORIGIN}/{slug}"))
                self.assertEqual(
                    [(i["name"], i["item"]) for i in items], expected)
                self.assertEqual([i["position"] for i in items],
                                 list(range(1, len(expected) + 1)))
                crumbs = "".join(
                    f'<li><a href="{h}">{l.replace("&", "&amp;")}</a></li>'
                    for h, l in spec["ancestors"])
                crumbs += f'<li><span aria-current="page">{spec["label"]}</span></li>'
                self.assertIn(f"<ol>{crumbs}</ol>", page)

    def test_static_seed_cards_are_real_crawlable_html(self):
        for slug, spec in LANDINGS.items():
            with self.subTest(slug=slug):
                page = self.page(slug)
                match = re.search(
                    r'<div class="gallery" data-topic-gallery aria-live="polite">(.*?)</div>',
                    page, re.S)
                self.assertIsNotNone(match)
                cards = re.findall(
                    r'<article class="coloring-card">(.*?)</article>', match.group(1), re.S)
                self.assertEqual(len(cards), len(spec["seeds"]))
                found = []
                for card in cards:
                    links = re.findall(r'href="/detail[.]html[?]id=([0-9a-z\-]+)"', card)
                    self.assertEqual(len(links), 2)
                    self.assertEqual(links[0], links[1])
                    image = re.search(
                        r'<img[^>]+src="/media/([^/]+)/thumb[.]webp"[^>]+alt="([^"]+)"', card)
                    self.assertIsNotNone(image)
                    self.assertEqual(image.group(1), links[0])
                    self.assertGreaterEqual(len(image.group(2)), 12)
                    found.append(links[0])
                self.assertEqual(found, spec["seeds"])

    def test_routing_and_internal_links_point_only_to_canonical_route(self):
        index = read("index.html")
        for slug in LANDINGS:
            with self.subTest(slug=slug):
                self.assertIn(f'{slug}: "/{slug}"', read("js/category-topic-discovery.js"))
                for script in ("js/app.js", "js/topic-landing.js"):
                    self.assertIn(f'{slug}: "/{slug}"', read(script))
                self.assertIn(f'href="/{slug}"', index)
                self.assertNotIn(f"?topic={slug}", index)
                self.assertNotIn(f"topic={slug}", self.page(slug))

    def test_container_and_clean_route_include_landings(self):
        docker = read("Dockerfile")
        nginx = read("deploy/nginx.conf")
        en_groups = [g.split("|") for g in
                     re.findall(r"\^/en/\(([^)]*)\)\$", nginx)]
        de_groups = [g.split("|") for g in
                     re.findall(r"\^/\(([^)]*)\)\$", nginx)]
        self.assertEqual(len(de_groups), 1)
        for slug in LANDINGS:
            with self.subTest(slug=slug):
                self.assertIn(slug + ".html", docker)
                self.assertIn(slug, de_groups[0])
                en_slug = EN_PATHS["/" + slug].lstrip("/")
                self.assertTrue(any(en_slug in g for g in en_groups))

    def test_sitemap_and_handoff_include_landings_in_order(self):
        root = ET.fromstring(read("sitemap.xml"))
        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls = [loc.text for loc in root.findall("sm:url/sm:loc", ns)]
        expected = [ORIGIN + p for p in SITEMAP_DE] + \
            [ORIGIN + "/en" + EN_PATHS.get(p, p) for p in SITEMAP_DE]
        self.assertEqual(urls, expected)
        handoff = json.loads(read("deploy/sitemap-publication-handoff-v1.json"))
        self.assertEqual(handoff["static_urls"], expected)
        generator = read("tools/coloring-pages-sitemap")
        self.assertIn("PILOT_TOPIC_ROUTES = (" + ", ".join(
            '"' + r + '"' for r in PILOT_ROUTES) + ")", generator)


class TopicLandingEnglishBuildTests(unittest.TestCase):
    """Build the real DE/EN pairs and pin hreflang + full EN localisation."""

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

    def alternates(self, page):
        return re.findall(
            r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)">', page)

    def test_hreflang_and_english_localisation(self):
        for slug, spec in LANDINGS.items():
            with self.subTest(slug=slug):
                de = (self.root / (slug + ".html")).read_text(encoding="utf-8")
                en = (self.root / "en" / (EN_PATHS["/" + slug].lstrip("/") + ".html")).read_text(encoding="utf-8")
                expected = [("de", f"{ORIGIN}/{slug}"),
                            ("en", f"{ORIGIN}/en{EN_PATHS['/' + slug]}"),
                            ("x-default", f"{ORIGIN}/{slug}")]
                self.assertEqual(self.alternates(de), expected)
                self.assertEqual(self.alternates(en), expected)
                self.assertIn('<html lang="en">', en)
                self.assertIn(f"<title>{spec['en_h1']} | Ausmalwiese</title>", en)
                self.assertIn(f'<link rel="canonical" href="{ORIGIN}/en{EN_PATHS["/" + slug]}">', en)
                self.assertIn(f'<h1 id="category-title">{spec["en_h1"]}</h1>', en)
                self.assertIn(spec["en_intro_start"], en)
                self.assertIn(spec["en_guide_h2"], en)
                self.assertNotRegex(
                    en, r"Malvorlagen|Drucken|Datenschutz|Startseite|Ausmalbilder|Vorschule")

    def test_english_json_ld_points_at_english_urls(self):
        for slug, spec in LANDINGS.items():
            with self.subTest(slug=slug):
                en = (self.root / "en" / (EN_PATHS["/" + slug].lstrip("/") + ".html")).read_text(encoding="utf-8")
                match = re.search(
                    r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>',
                    en, re.S)
                self.assertIsNotNone(match)
                data = json.loads(match.group(1))
                items = data["itemListElement"]
                expected = [("Home", ORIGIN + "/en/")]
                for href, _label in spec["ancestors"][1:]:
                    expected.append((ANC_EN[href], ORIGIN + "/en" + EN_PATHS.get(href, href)))
                expected.append((spec["label_en"], f"{ORIGIN}/en{EN_PATHS['/' + slug]}"))
                self.assertEqual([(i["name"], i["item"]) for i in items], expected)


if __name__ == "__main__":
    unittest.main()
