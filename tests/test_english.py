import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from urllib.parse import urljoin

from tools.build_english import EN_PAGES, ORIGIN, PAGES, READERS, build, en_file_name

ROOT = Path(__file__).resolve().parents[1]


class EnglishSiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root = Path(tmp.name)
        for name in PAGES:
            shutil.copy(ROOT / (name + ".html"), cls.root)
        shutil.copytree(ROOT / "js", cls.root / "js")
        build(cls.root)

    def test_static_pairs_and_navigation(self):
        for name, path in PAGES.items():
            with self.subTest(page=name):
                de = (self.root / (name + ".html")).read_text()
                en_path = EN_PAGES[name]
                en = (self.root / "en" / en_file_name(en_path)).read_text()
                self.assertIn('<html lang="en">', en)
                self.assertIn(f'hreflang="de" href="{path}" aria-label="Deutsch"', en)
                self.assertIn(f'hreflang="en" href="{en_path}" aria-label="English"', de)
                self.assertNotIn('src="/media/', en)
                self.assertNotRegex(en, 'Malvorlagen|Drucken|Datenschutz|Startseite|Ausmalbilder|Vorschule')
                if name not in ("detail", "print"):
                    for page in [de, en]:
                        for locale, target in [('de', path), ('en', en_path)]:
                            self.assertIn(f'rel="alternate" hreflang="{locale}" href="{ORIGIN}{target}"', page)
                        self.assertIn(f'rel="alternate" hreflang="x-default" href="{ORIGIN}{path}"', page)
                    self.assertIn(f'rel="canonical" href="{ORIGIN}{en_path}"', en)
                else:
                    self.assertNotIn('rel="canonical"', en)
                for anchor in re.findall(r'<a\b[^>]*>', en):
                    href = re.search(r'href="([^"]+)"', anchor)
                    if href and 'data-language-link' not in anchor and not href[1].startswith('mailto:'):
                        self.assertTrue(urljoin(en_path, href[1]).startswith('/en/'), anchor)
                for script in re.findall(r'<script[^>]+src="([^"?]+)', en):
                    self.assertTrue((self.root / script.lstrip('/')).is_file(), script)
                # Deferred scripts run in document order, and a reader may
                # call AusmalEnglish.read the moment its fetch resolves.
                # Its dependencies must come first on every page, including
                # the calendar, whose reader is loaded from the head.
                scripts = re.findall(r'<script[^>]+src="([^"?]+)', en)
                self.assertEqual(scripts.count('/js/activity-media.js'), 1, scripts)
                self.assertLess(scripts.index('/js/activity-media.js'),
                                scripts.index('/js/english-titles.js'))
                self.assertLess(scripts.index('/js/english-titles.js'),
                                scripts.index('/js/english.js'))
                for script in scripts:
                    if script.startswith('/en/js/') and script.rsplit('/', 1)[1] in READERS:
                        self.assertLess(scripts.index('/js/english.js'),
                                        scripts.index(script), script)

    def test_english_clients_use_localized_catalogue(self):
        for name in READERS:
            js = (self.root / "en/js" / name).read_text()
            self.assertIn("AusmalEnglish.read(", js, name)
            self.assertNotIn('fetch("catalog.json"', js, name)
        self.assertIn('content="noindex"', (self.root / "en/print.html").read_text())
        self.assertIn('/en/detail.html?id=', (self.root / 'en/js/print-basket-ui.mjs').read_text())
        self.assertIn('BASKET_STORAGE_KEY = "ausmalwiese-print-basket-v1"', (self.root / 'en/js/print-basket-storage.mjs').read_text())

    def test_localized_activity(self):
        subprocess.run(["node", str(ROOT / "tests/english.mjs")], cwd=self.root, check=True)
