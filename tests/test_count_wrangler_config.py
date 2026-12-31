#!/usr/bin/env python3
"""Offline validation for the minimal count Worker Wrangler config (#856)."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "cloudflare" / "wrangler.count.json"
WORKER = ROOT / "cloudflare" / "count-worker.mjs"
EXPECTED_WORKER_SHA256 = "7f60e4372aabe3daf49de55fab6fa8029fdab6dcb5083d556a82e48b6a491f91"

ROUTES = [
    {"pattern": "ausmalwiese.de/count", "zone_name": "ausmalwiese.de"},
    {"pattern": "www.ausmalwiese.de/count", "zone_name": "ausmalwiese.de"},
]
OBSERVABILITY = {
    "logs": {"enabled": True},
    "traces": {"enabled": False},
}


class CountWranglerConfigTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = json.loads(CONFIG.read_text(encoding="utf-8"))

    def test_closed_top_level_contract(self):
        self.assertEqual(
            set(self.config),
            {
                "name",
                "main",
                "compatibility_date",
                "workers_dev",
                "preview_urls",
                "no_bundle",
                "observability",
                "routes",
            },
        )
        self.assertEqual(self.config["name"], "coloring-pages-count-v1")
        self.assertEqual(self.config["main"], "./count-worker.mjs")
        self.assertEqual(self.config["compatibility_date"], "2026-10-18")
        self.assertIs(self.config["workers_dev"], False)
        self.assertIs(self.config["preview_urls"], False)
        self.assertIs(self.config["no_bundle"], True)
        for forbidden in ("vars", "secrets", "ratelimits", "account_id", "zone_id", "send_email"):
            self.assertNotIn(forbidden, self.config)

    def test_exact_worker_source_is_pinned(self):
        raw = WORKER.read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), EXPECTED_WORKER_SHA256)
        text = raw.decode("utf-8")
        self.assertIn('"/count"', text)
        self.assertIn("https://gc.rozkalns.net/count", text)
        self.assertIn("__Host-aw-analytics-optout", text)
        for forbidden in ("127.0.0.1", "9194", "/api/stats", "goatcounter.ausmalwiese.invalid"):
            self.assertNotIn(forbidden, text)

    def test_only_two_narrow_count_routes(self):
        self.assertEqual(self.config["routes"], ROUTES)
        patterns = [route["pattern"] for route in self.config["routes"]]
        self.assertEqual(len(patterns), len(set(patterns)))
        for pattern in patterns:
            self.assertNotIn("*", pattern)
            self.assertNotIn("?", pattern)
            self.assertNotIn("#", pattern)
            self.assertTrue(pattern.endswith("/count"))

    def test_observability_exactly_preserves_live_logs_without_traces(self):
        self.assertEqual(self.config["observability"], OBSERVABILITY)
        self.assertEqual(set(self.config["observability"]), {"logs", "traces"})
        self.assertEqual(set(self.config["observability"]["logs"]), {"enabled"})
        self.assertEqual(set(self.config["observability"]["traces"]), {"enabled"})
        self.assertIs(self.config["observability"]["logs"]["enabled"], True)
        self.assertIs(self.config["observability"]["traces"]["enabled"], False)


if __name__ == "__main__":
    unittest.main()
