"""Offline contract tests: no GoatCounter instance, token or network."""
from dataclasses import replace
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import goatcounter_server_count as count

CATALOG = [
    {"id": "0123456", "preview": "fixture.webp", "print": "fixture.png"},
    {"id": "7654321", "pages": [{"preview": "fixture.webp", "print": "fixture.png"}]},
    {"id": "1234567", "hidden": True, "preview": "fixture.webp", "print": "fixture.png"},
]
REQUEST = count.OriginRequest(
    host="ausmalwiese.de", method="GET", path="/detail.html",
    status=200, content_type="text/html; charset=utf-8", eligible=True,
    query="id=0123456&private=SYNTHETIC-SENTINEL",
)


class ServerCountTests(unittest.TestCase):
    def test_exact_minimized_body(self):
        body = count.count_body(replace(REQUEST, country="DE", source="google"), CATALOG)
        self.assertEqual(json.loads(body), {
            "no_sessions": True, "hits": [{
                "path": "/origin-request/ausmalbild/0123456",
                "ref": "Google", "location": "DE"}],
        })
        self.assertNotIn(b"SYNTHETIC-SENTINEL", body)

    def test_allowed_routes(self):
        for path, target in count.ROUTES.items():
            body = count.count_body(replace(REQUEST, path=path, query="discard=private"), CATALOG)
            self.assertEqual(json.loads(body), {"no_sessions": True, "hits": [
                {"path": "/origin-request" + target}]})
        self.assertEqual(json.loads(count.count_body(
            replace(REQUEST, query="id=7654321"), CATALOG))["hits"][0]["path"],
            "/origin-request/ausmalbild/7654321")

    def test_ineligible_requests(self):
        for changes in (
            {"host": "preview.ausmalwiese.de"}, {"eligible": False},
            {"method": "HEAD"}, {"method": "POST"}, {"status": 304},
            {"status": 308}, {"status": 403}, {"status": 404}, {"status": 500},
            {"content_type": "image/png"}, {"path": "/print.html"},
            {"path": "/stats.html"}, {"path": "/traffic.html"}, {"path": "/health"},
            {"path": "/kita/"}, {"path": "/admin"}, {"path": "/api/v0/count"},
            {"path": "/media/image.png"}, {"query": "id=1234567"},
            {"query": "id=9999999"}, {"query": "id=0123456&id=7654321"},
            {"query": "%69d=0123456"}, {"query": "ID=0123456"},
            {"query": "id=0123456&x=%GG"}, {"query": "id=" + "0" * 2048},
            {"country": "DE-BE"}, {"country": "XX"}, {"country": "de"},
            {"source": "https://example.test/private"}, {"source": "unknown-value"},
        ):
            with self.subTest(changes=changes):
                self.assertIsNone(count.count_body(replace(REQUEST, **changes), CATALOG))
        for catalog in (None, {}, CATALOG * 2):
            self.assertIsNone(count.count_body(REQUEST, catalog))

    def test_default_and_partial_gates_do_not_call_transport(self):
        def forbidden(*args):
            self.fail("Transport must not be called")
        for gates in ({}, {"legal_release": True}, {"isolated_aggregate_site_verified": True}):
            self.assertEqual(count.submit_once(REQUEST, CATALOG, forbidden, **gates), "DISABLED")
        self.assertEqual(count.submit_once(replace(REQUEST, eligible=False), CATALOG,
            forbidden, legal_release=True, isolated_aggregate_site_verified=True), "DROPPED")

    def test_single_attempt_no_retry_or_fallback(self):
        for status in (202, 200, 400, 429, 500, None, OSError("synthetic transport failure")):
            calls = []
            def transport(endpoint, body):
                calls.append((endpoint, body))
                if isinstance(status, Exception):
                    raise status
                return status
            result = count.submit_once(REQUEST, CATALOG, transport,
                legal_release=True, isolated_aggregate_site_verified=True)
            self.assertEqual(result, "ACCEPTED" if status == 202 else "DELIVERY_UNKNOWN")
            self.assertEqual(calls, [(count.COUNT_ENDPOINT, count.count_body(REQUEST, CATALOG))])

    def test_not_wired_in_default_application(self):
        for name in ("Dockerfile", "deploy/nginx.conf", "deploy/docker-compose.simple.yml",
                     "js/goatcounter-simple.js"):
            self.assertNotIn("goatcounter_server_count", (ROOT / name).read_text(encoding="utf-8"))
        self.assertIn('data-goatcounter-simple="consent"', (ROOT / "index.html").read_text())


if __name__ == "__main__":
    unittest.main()
