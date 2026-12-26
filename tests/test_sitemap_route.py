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
                                "https://ausmalwiese.de/haustiere","https://ausmalwiese.de/blockwelt","https://ausmalwiese.de/berufe","https://ausmalwiese.de/ausschneiden","https://ausmalwiese.de/tanzen","https://ausmalwiese.de/autos","https://ausmalwiese.de/drachen","https://ausmalwiese.de/baufahrzeuge","https://ausmalwiese.de/deutschland","https://ausmalwiese.de/babys","https://ausmalwiese.de/maerchen","https://ausmalwiese.de/wetter","https://ausmalwiese.de/einsatzfahrzeuge","https://ausmalwiese.de/verkehrsmittel","https://ausmalwiese.de/nikolaus","https://ausmalwiese.de/kuchen-suesses","https://ausmalwiese.de/lesen","https://ausmalwiese.de/schulanfang","https://ausmalwiese.de/kalender.html",
                "https://ausmalwiese.de/en/",
                "https://ausmalwiese.de/en/preschool",
                "https://ausmalwiese.de/en/animals",
                "https://ausmalwiese.de/en/vehicles",
                "https://ausmalwiese.de/en/alphabet",
                "https://ausmalwiese.de/en/learning",
                "https://ausmalwiese.de/en/characters",
                "https://ausmalwiese.de/en/seasons",
                "https://ausmalwiese.de/en/food-and-nature",
                "https://ausmalwiese.de/en/autumn",
                "https://ausmalwiese.de/en/halloween",
                "https://ausmalwiese.de/en/christmas",
                "https://ausmalwiese.de/en/winter",
                "https://ausmalwiese.de/en/advent",
                "https://ausmalwiese.de/en/summer",
                "https://ausmalwiese.de/en/spring",
                "https://ausmalwiese.de/en/easter",
                "https://ausmalwiese.de/en/flowers",
                "https://ausmalwiese.de/en/sports",
                "https://ausmalwiese.de/en/unicorns",
                "https://ausmalwiese.de/en/dinosaurs",
                "https://ausmalwiese.de/en/farm",
                "https://ausmalwiese.de/en/fruit",
                "https://ausmalwiese.de/en/vegetables",
                "https://ausmalwiese.de/en/sea-animals",
                "https://ausmalwiese.de/en/space",
                "https://ausmalwiese.de/en/numbers",
                "https://ausmalwiese.de/en/wild-animals",
                "https://ausmalwiese.de/en/letters",
                "https://ausmalwiese.de/en/st-martins-day",
                "https://ausmalwiese.de/en/people",
                                "https://ausmalwiese.de/en/pets","https://ausmalwiese.de/en/block-world","https://ausmalwiese.de/en/jobs","https://ausmalwiese.de/en/cutting-out","https://ausmalwiese.de/en/dancing","https://ausmalwiese.de/en/cars","https://ausmalwiese.de/en/dragons","https://ausmalwiese.de/en/construction-vehicles","https://ausmalwiese.de/en/germany","https://ausmalwiese.de/en/babies","https://ausmalwiese.de/en/fairy-tales","https://ausmalwiese.de/en/weather","https://ausmalwiese.de/en/emergency-vehicles","https://ausmalwiese.de/en/transportation","https://ausmalwiese.de/en/st-nicholas-day","https://ausmalwiese.de/en/cakes-and-sweets","https://ausmalwiese.de/en/reading","https://ausmalwiese.de/en/back-to-school","https://ausmalwiese.de/en/calendar.html",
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
