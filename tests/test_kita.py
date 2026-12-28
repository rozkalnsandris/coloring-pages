"""Routing/asset contracts and the small Kita controller (Node, no npm packages)."""
import hashlib
import json
import re
import shutil
import subprocess
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Assets(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'script':
            self.urls.append(attrs['src'])
        if tag == 'link' and attrs.get('rel') == 'stylesheet':
            self.urls.append(attrs['href'])


class KitaTests(unittest.TestCase):
    def test_packaged_route_and_versioned_assets(self):
        docker = (ROOT / 'Dockerfile').read_text()
        copy_lines = [line for line in docker.splitlines() if line.startswith('COPY ') and '/usr/share/nginx/html/' in line]
        self.assertTrue(any('kita.html' in line.split() for line in copy_lines))
        self.assertTrue(any('kita-herbst.html' in line.split() for line in copy_lines))
        nginx = (ROOT / 'deploy/nginx.conf').read_text()
        route = nginx.split('location = /kita {')[1].split('}')[0]
        self.assertIn('try_files /kita.html =404;', route)
        self.assertIn('Cache-Control "no-cache"', route)
        self.assertIn('return 308 /kita$is_args$args;', nginx)
        package_route = nginx.split('location = /kita/herbst {')[1].split('}')[0]
        self.assertIn('try_files /kita-herbst.html =404;', package_route)
        self.assertIn('Cache-Control "no-cache"', package_route)
        assets = Assets()
        assets.feed((ROOT / 'kita.html').read_text())
        for url in assets.urls:
            if url.startswith('https:'):
                continue
            path, version = url.split('?v=')
            self.assertTrue((ROOT / path).is_file())
            if path != 'js/stats.js':  # Existing shared semantic version.
                self.assertEqual(version, hashlib.sha256((ROOT / path).read_bytes()).hexdigest()[:16])
        self.assertLess(assets.urls.index(next(x for x in assets.urls if x.startswith('js/app.js'))),
                        assets.urls.index(next(x for x in assets.urls if x.startswith('js/kita.js'))))

    def test_worksheet_discovery_is_static_and_descriptive(self):
        html = (ROOT / 'kita.html').read_text(encoding='utf-8')
        main = html.split('<main ', 1)[1].split('</main>', 1)[0]
        topics = main.split('<section id="themen"', 1)[1].split('</section>', 1)[0]
        self.assertIn('href="#themen">Arbeitsblätter nach Themen entdecken', main)
        self.assertLess(main.index('id="themen"'), main.index('id="pakete"'))
        self.assertLess(main.index('id="themen"'), main.index('data-kita-examples'))
        self.assertIn('aria-labelledby="kita-topics-title"', topics)
        for route, label in [
            ('/lernen', 'Lernaufgaben'),
            ('/alphabet', 'Alphabet &amp; Buchstaben'),
            ('/tiere', 'Tier-Malvorlagen'),
            ('/fahrzeuge', 'Fahrzeug-Malvorlagen'),
            ('/jahreszeiten', 'Jahreszeiten &amp; Feste'),
        ]:
            with self.subTest(route=route):
                self.assertIn(f'href="{route}">{label}', topics)
                destination = (ROOT / (route[1:] + '.html')).read_text(encoding='utf-8')
                self.assertIn(f'rel="canonical" href="https://ausmalwiese.de{route}"', destination)
        self.assertIn('href="/kita/herbst">Herbst-Paket ansehen', main)
        self.assertIn('eine kleine Auswahl', main)
        self.assertIn('href="#themen">Weitere Themen entdecken', main)
        self.assertIn('href="index.html#neu">Alle Vorlagen ansehen', main)
        self.assertIn('rel="canonical" href="https://ausmalwiese.de/kita"', html)

    def test_kita_seo_metadata_and_six_initial_example_cards(self):
        html = (ROOT / 'kita.html').read_text(encoding='utf-8')
        controller = (ROOT / 'js/kita.js').read_text(encoding='utf-8')
        self.assertEqual(html.count('<title>'), 1)
        self.assertEqual(html.count('<h1 '), 1)
        self.assertEqual(html.count('name="description"'), 1)
        self.assertEqual(html.count('rel="canonical"'), 1)
        self.assertIn('<title>Kostenlose Ausmalbilder für Kita &amp; Vorschule | Ausmalwiese</title>', html)
        self.assertIn('<h1 id="kita-title">Kostenlose Ausmalbilder<br><span class="title-blue">für Kita &amp; Vorschule</span></h1>', html)
        self.assertIn('content="Kostenlose Ausmalbilder, Malvorlagen und Lernaufgaben für Kinder in Kita und Vorschule. Einfach auswählen, auf A4 ausdrucken – ohne Anmeldung."', html)
        self.assertIn('<html lang="de">', html)
        self.assertIn('rel="canonical" href="https://ausmalwiese.de/kita"', html)
        self.assertNotIn('content="noindex"', html)
        gallery = html.split('<div class="gallery" data-kita-examples>', 1)[1].split('</div>', 1)[0]
        cards = re.findall(r'<article class="coloring-card">(.*?)</article>', gallery, re.S)
        seeds = [
            ('3147286', 'Dino Baby'),
            ('7078476', 'Feuerwehrauto'),
            ('cp-000008', 'Deutsches Alphabet – A'),
            ('7884237', 'Eule zum Ausschneiden und Zusammensetzen'),
            ('2612596', 'Tulpe Einfach'),
            ('0821068', 'Fröhliches Kätzchen'),
        ]
        self.assertEqual(len(cards), len(seeds))
        self.assertEqual(json.loads(re.search(r'const EXAMPLE_IDS = (\[.*?\]);', controller).group(1)),
                         [id_ for id_, _ in seeds])
        for card, (id_, title) in zip(cards, seeds):
            with self.subTest(id=id_):
                self.assertEqual(re.findall(r'href="([^"]+)"', card),
                                 [f'/detail?id={id_}'] * 2)
                self.assertIn(f'<img src="/media/{id_}/thumb.webp" alt="{title}" loading="lazy">', card)
                self.assertIn(f'<h3><a href="/detail?id={id_}">{title}</a></h3>', card)
        self.assertIn('Die aktuelle Verfügbarkeit siehst du auf der jeweiligen Detailseite.', html)
        self.assertIn('Ohne JavaScript bleibt diese Beispielauswahl sichtbar.', html)
        self.assertIn('data-action-print', (ROOT / 'detail.html').read_text(encoding='utf-8'))

    def test_slash_redirects_are_relative_and_query_preserving(self):
        nginx = (ROOT / 'deploy/nginx.conf').read_text()
        redirects = {
            '/kita/': '/kita',
            '/kita/herbst/': '/kita/herbst',
            '/kita/winter/': '/kita/winter',
            '/en/preschool/autumn/': '/en/preschool/autumn',
            '/en/preschool/winter/': '/en/preschool/winter',
            '/en': '/en/',
        }
        for path, target in redirects.items():
            with self.subTest(path=path):
                marker = f'location = {path} {{'
                self.assertEqual(nginx.count(marker), 1)
                block = nginx.split(marker, 1)[1].split('}', 1)[0]
                self.assertIn('absolute_redirect off;', block)
                self.assertIn(f'return 308 {target}$is_args$args;', block)
        # Relative redirects must remain local to the routes checked above,
        # plus the single EN legacy-slug map location (test_en_slugs.py).
        self.assertEqual(nginx.count('absolute_redirect off;'), len(redirects) + 1)

    def run_controller(self, catalog, campaign='dortmund-01', ok=True):
        if not shutil.which('node'):
            self.skipTest('Node is needed for the dependency-free browser-controller check')
        harness = r'''
const vm = require('node:vm');
const fs = require('node:fs');
const fixture = JSON.parse(process.argv[1]);
const links = [
  {href:'http://site.test/index.html#neu'},
  {href:'http://site.test/detail?id=3147286'},
  {href:'http://elsewhere.test/index.html'},
  {href:'http://site.test/kita#beispiele'},
];
let cards = [{id:'initial-static-card'}], visits = 0, fetches = [];
const status = {hidden:false, textContent:'Loading'};
const target = {replaceChildren: (...items) => cards = items, querySelectorAll: () => cards.flatMap(card => card.links || [])};
const context = {
  URL, URLSearchParams,
  location: {search:'?campaign='+encodeURIComponent(fixture.campaign),
    href:'http://site.test/kita', origin:'http://site.test'},
  document: {querySelector: (selector) => selector === '[data-kita-examples]' ? target : status,
    querySelectorAll: () => links},
  window: {ColoringStats:{trackVisit: () => visits++}},
  fetch: async (url, options) => {fetches.push({url, options});
    return {ok:fixture.ok, json:async () => fixture.catalog};},
  createCatalogCard: (entry) => ({id:entry.id, title:entry.title, thumb:entry.thumb, links:[{href:`http://site.test/detail?id=${entry.id}`}]}),
};
vm.runInNewContext(fs.readFileSync('js/kita.js','utf8'), context);
setImmediate(() => console.log(JSON.stringify({cards, status, visits, links, fetches})));
'''
        result = subprocess.run(['node', '-e', harness, json.dumps({
            'catalog': catalog, 'campaign': campaign, 'ok': ok,
        })], cwd=ROOT, capture_output=True, text=True, check=True)
        return json.loads(result.stdout)

    def test_only_reviewed_ids_use_current_catalog_content(self):
        result = self.run_controller([
            {'id': 'unreviewed', 'title': 'Dino', 'thumb': '/other.webp', 'category': 'tiere'},
            {'id': '7078476', 'title': 'Current fire engine title', 'thumb': '/new-fire.webp'},
            {'id': '3147286', 'title': 'Current dinosaur title', 'thumb': '/new-dino.webp'},
            None,
        ])
        self.assertEqual([x['id'] for x in result['cards']], ['3147286', '7078476'])
        self.assertEqual(result['cards'][0]['thumb'], '/new-dino.webp')
        self.assertEqual(result['cards'][1]['title'], 'Current fire engine title')
        self.assertEqual(result['cards'][0]['links'][0]['href'], 'http://site.test/detail?id=3147286&campaign=dortmund-01')
        self.assertTrue(result['status']['hidden'])
        self.assertEqual(result['visits'], 1)
        self.assertEqual(result['fetches'], [{'url': 'catalog.json'}])

    def test_empty_invalid_and_failed_catalog_keep_fallback(self):
        for catalog, ok in [([], True), ({'error': 'invalid'}, True), ([], False)]:
            with self.subTest(catalog=catalog, ok=ok):
                result = self.run_controller(catalog, ok=ok)
                self.assertFalse(result['status']['hidden'])
                self.assertEqual(result['cards'], [])
                self.assertIn('nicht verfügbar', result['status']['textContent'])

    def test_campaign_is_allowlisted_and_only_added_to_catalog_and_detail(self):
        result = self.run_controller([])
        self.assertEqual(result['links'][0]['href'], 'http://site.test/index.html?campaign=dortmund-01#neu')
        self.assertEqual(result['links'][1]['href'], 'http://site.test/detail?id=3147286&campaign=dortmund-01')
        self.assertEqual(result['links'][2]['href'], 'http://elsewhere.test/index.html')
        self.assertEqual(result['links'][3]['href'], 'http://site.test/kita#beispiele')
        result = self.run_controller([], campaign='recipient@example.com')
        self.assertEqual(result['links'][0]['href'], 'http://site.test/index.html#neu')


if __name__ == '__main__':
    unittest.main()
