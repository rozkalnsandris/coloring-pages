#!/usr/bin/env python3
"""Contract for the server-side unique visitor census (Andris 2026-12-29).

Andris reversed the #182 removal for this narrowly defined configuration:
a Zensus count with no cookies, no localStorage access and no fingerprint,
where the raw IP is never stored and only period-scoped HMAC hashes live
until the period (day / ISO week / calendar month) ends.
"""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]


def read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


class UniqueVisitorRoutesTests(unittest.TestCase):
    def test_routes_include_census_function_and_endpoint(self):
        routes = json.loads(read("_routes.json"))
        # Wrangler rejects include rules overlapping a splat, so the census
        # include list is exactly the splat; coverage is what matters.
        self.assertEqual(["/*"], routes["include"])
        def covered(path):
            def matches(pattern):
                return path.startswith(pattern[:-1]) if pattern.endswith("/*") else path == pattern
            return any(matches(p) for p in routes["include"]) and not any(matches(p) for p in routes["exclude"])
        for kept in ("/", "/detail", "/en/detail", "/kita/herbst", "/kita/winter", "/api/uniques"):
            self.assertTrue(covered(kept), kept)
        for excluded in ("/js/app.js", "/css/app.css", "/assets/x.webp", "/media/x.png",
                         "/api/stats/traffic", "/traffic", "/traffic.html", "/stats.html", "/sitemap.xml"):
            self.assertFalse(covered(excluded), excluded)

    def test_routes_exclude_assets_and_dashboards(self):
        routes = json.loads(read("_routes.json"))
        for excluded in (
            "/js/*", "/css/*", "/assets/*", "/media/*", "/api/stats/*",
            "/favicon.ico", "/robots.txt", "/sitemap.xml", "/catalog.json",
            "/topics.json", "/categories.json", "/category-topics.json",
            "/legacy-id-aliases.json", "/google7e69cee667102729.html",
            "/traffic", "/traffic.html", "/stats", "/stats.html",
        ):
            self.assertIn(excluded, routes["exclude"])


class UniqueVisitorMiddlewareTests(unittest.TestCase):
    def test_middleware_counts_only_public_html_pageviews(self):
        mw = read("functions/_middleware.js")
        self.assertIn('"ausmalwiese.de"', mw)
        self.assertIn('"www.ausmalwiese.de"', mw)
        self.assertIn("botManagement?.verifiedBot", mw)
        self.assertIn("context.waitUntil", mw)
        self.assertIn('contentType.includes("text/html")', mw)
        self.assertIn('request.method === "GET"', mw)
        self.assertIn("response.status === 200", mw)
        self.assertIn('url.pathname.startsWith("/api/")', mw)
        self.assertIn("cf-connecting-ip", mw)
        self.assertIn("VISITOR_HMAC_KEY", mw)
        self.assertIn("recordUnique", mw)

    def test_census_module_never_stores_raw_ip_or_uses_browser_storage(self):
        mod = read("functions/_unique-visitors.js")
        self.assertIn("unique_visitor_hashes", mod)
        self.assertIn("unique_period_totals", mod)
        self.assertIn("VISITOR_HMAC_KEY", mod)
        self.assertIn("HMAC", mod)
        self.assertNotIn("localStorage.getItem", mod)
        self.assertNotIn("localStorage.setItem", mod)
        self.assertNotIn("sessionStorage", mod)
        self.assertNotIn("document.cookie", mod)
        api = read("functions/api/uniques.js")
        # Zone cache rules can override origin no-store at the edge, so the
        # endpoint must also send the Cloudflare-specific no-store headers
        # and the dashboard must cache-bust its fetch (live incident
        # 2026-12-29: frozen zero snapshot served with cf-cache-status HIT).
        self.assertIn('"cdn-cache-control": "no-store"', api)
        self.assertIn('"cloudflare-cdn-cache-control": "no-store"', api)
        self.assertIn("onRequestGet", api)
        self.assertIn("uniques_not_configured", api)
        self.assertIn("no-store", api)
        self.assertIn("noindex", api)


class UniqueVisitorSurfaceTests(unittest.TestCase):
    def test_datenschutz_describes_census(self):
        html = read("datenschutz.html")
        self.assertIn("Zensuszählung", html)
        self.assertIn("HMAC", html)
        self.assertIn("§ 25 TDDDG", html)
        self.assertIn("Art. 6 Abs. 1 lit. f DSGVO", html)

    def test_traffic_page_has_census_elements(self):
        html = read("traffic.html")
        self.assertIn("data-traffic-unique", html)
        self.assertIn("data-traffic-unique-week", html)
        self.assertIn("data-traffic-unique-month", html)
        self.assertIn("data-traffic-unique-history", html)
        js = read("js/traffic-admin.js")
        self.assertIn("loadUniques", js)
        self.assertIn("/api/uniques?ts=${Date.now()}", js)

    def test_schema_and_migration_define_census_tables(self):
        for rel in ("cloudflare/stats-schema.sql",
                    "cloudflare/stats-unique-visitors-migration.sql"):
            sql = read(rel)
            self.assertIn("CREATE TABLE IF NOT EXISTS unique_visitor_hashes", sql)
            self.assertIn("CREATE TABLE IF NOT EXISTS unique_period_totals", sql)

    def test_stats_worker_unique_metric_stays_as_is(self):
        # The stats Worker keeps its Cloudflare-only traffic role; the census
        # lives in Pages Functions, not in this Worker (task boundary).
        worker = read("cloudflare/stats-worker.js")
        self.assertIn('unique_visitors_basis:"removed-no-persistent-visitor-metric"', worker)
        self.assertIn('uniqueVisitorsStatus = "removed"', worker)


class UniqueVisitorNodeTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "Node required")
    def test_period_keys_and_hmac_vectors(self):
        result = subprocess.run(
            ["node", "--test", "tests/test_unique_visitors.mjs"],
            cwd=ROOT, text=True, capture_output=True, timeout=60, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout[-2000:] + result.stderr[-2000:])


if __name__ == "__main__":
    unittest.main()
