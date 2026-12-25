"""Contract for optional runtime sitemap routing without changing publication."""

import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def location_body(nginx: str, spec: str) -> str:
    pattern = re.compile(
        r"(?m)^[ \t]*location[ \t]+" + re.escape(spec)
        + r"[ \t]*\{([^{}]*)\}"
    )
    matches = pattern.findall(nginx)
    if len(matches) != 1:
        raise AssertionError(f"expected exactly one nginx location: {spec}")
    return matches[0]


class SitemapRouteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.nginx = (ROOT / "deploy/nginx.conf").read_text(encoding="utf-8")

    def test_exact_sitemap_location_checks_read_only_public_store_first(self):
        body = location_body(self.nginx, "= /sitemap.xml")
        self.assertIn("root /var/lib/coloring-pages/public;", body)
        self.assertIn("try_files /sitemap.xml @static_sitemap;", body)
        self.assertIn('add_header Cache-Control "no-cache" always;', body)
        self.assertNotIn("proxy_pass", body)
        self.assertNotIn("rewrite", body)

    def test_missing_dynamic_sitemap_falls_back_to_static_file_only(self):
        body = location_body(self.nginx, "@static_sitemap")
        self.assertIn("root /usr/share/nginx/html;", body)
        self.assertIn("try_files /sitemap.xml =404;", body)
        self.assertIn('add_header Cache-Control "no-cache" always;', body)
        self.assertNotIn("alias", body)
        self.assertNotIn("proxy_pass", body)

    def test_existing_static_sitemap_is_preserved_in_image(self):
        docker = (ROOT / "Dockerfile").read_text(encoding="utf-8")
        self.assertIn("COPY robots.txt sitemap.xml /usr/share/nginx/html/", docker)
        static = ROOT / "sitemap.xml"
        root = ET.parse(static).getroot()
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls = [x.text for x in root.findall("s:url/s:loc", ns)]
        self.assertEqual(
            urls,
            [
                "https://ausmalwiese.de/",
                "https://ausmalwiese.de/kita",
                "https://ausmalwiese.de/tiere",
                "https://ausmalwiese.de/fahrzeuge",
                "https://ausmalwiese.de/alphabet",
                "https://ausmalwiese.de/lernen",
                "https://ausmalwiese.de/figuren",
                "https://ausmalwiese.de/jahreszeiten",
                "https://ausmalwiese.de/essen-natur",
                "https://ausmalwiese.de/herbst",
                "https://ausmalwiese.de/halloween",
                "https://ausmalwiese.de/weihnachten",
                "https://ausmalwiese.de/winter",
                "https://ausmalwiese.de/advent",
                "https://ausmalwiese.de/sommer",
                "https://ausmalwiese.de/fruehling",
                "https://ausmalwiese.de/ostern",
                "https://ausmalwiese.de/blumen",
                "https://ausmalwiese.de/sport",
                "https://ausmalwiese.de/einhoerner",
                "https://ausmalwiese.de/dinosaurier",
                "https://ausmalwiese.de/bauernhof",
                "https://ausmalwiese.de/obst",
                "https://ausmalwiese.de/gemuese",
                "https://ausmalwiese.de/meerestiere",
                "https://ausmalwiese.de/weltraum",
                "https://ausmalwiese.de/zahlen-lernen",
                "https://ausmalwiese.de/wildtiere",
                "https://ausmalwiese.de/buchstaben",
                "https://ausmalwiese.de/sankt-martin",
                "https://ausmalwiese.de/menschen",
                                "https://ausmalwiese.de/haustiere","https://ausmalwiese.de/blockwelt","https://ausmalwiese.de/berufe","https://ausmalwiese.de/ausschneiden","https://ausmalwiese.de/kalender.html",
                "https://ausmalwiese.de/en/",
                "https://ausmalwiese.de/en/kita",
                "https://ausmalwiese.de/en/tiere",
                "https://ausmalwiese.de/en/fahrzeuge",
                "https://ausmalwiese.de/en/alphabet",
                "https://ausmalwiese.de/en/lernen",
                "https://ausmalwiese.de/en/figuren",
                "https://ausmalwiese.de/en/jahreszeiten",
                "https://ausmalwiese.de/en/essen-natur",
                "https://ausmalwiese.de/en/herbst",
                "https://ausmalwiese.de/en/halloween",
                "https://ausmalwiese.de/en/weihnachten",
                "https://ausmalwiese.de/en/winter",
                "https://ausmalwiese.de/en/advent",
                "https://ausmalwiese.de/en/sommer",
                "https://ausmalwiese.de/en/fruehling",
                "https://ausmalwiese.de/en/ostern",
                "https://ausmalwiese.de/en/blumen",
                "https://ausmalwiese.de/en/sport",
                "https://ausmalwiese.de/en/einhoerner",
                "https://ausmalwiese.de/en/dinosaurier",
                "https://ausmalwiese.de/en/bauernhof",
                "https://ausmalwiese.de/en/obst",
                "https://ausmalwiese.de/en/gemuese",
                "https://ausmalwiese.de/en/meerestiere",
                "https://ausmalwiese.de/en/weltraum",
                "https://ausmalwiese.de/en/zahlen-lernen",
                "https://ausmalwiese.de/en/wildtiere",
                "https://ausmalwiese.de/en/buchstaben",
                "https://ausmalwiese.de/en/sankt-martin",
                "https://ausmalwiese.de/en/menschen",
                                "https://ausmalwiese.de/en/haustiere","https://ausmalwiese.de/en/blockwelt","https://ausmalwiese.de/en/berufe","https://ausmalwiese.de/en/ausschneiden","https://ausmalwiese.de/en/kalender.html",
            ],
        )

    def test_runtime_content_mount_stays_read_only(self):
        compose = (ROOT / "deploy/docker-compose.simple.yml").read_text(
            encoding="utf-8"
        )
        self.assertIn(
            "coloring_pages_content:/var/lib/coloring-pages/public:ro", compose
        )
        self.assertNotIn("/srv/coloring-pages-content/inbox", self.nginx)


if __name__ == "__main__":
    unittest.main()
