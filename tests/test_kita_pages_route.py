#!/usr/bin/env python3
"""The nested DE Kita package route must reach Pages, not only nginx.

Regression guard for the 2026-12-28 live failure: /kita/herbst answered
with the homepage on Cloudflare Pages because the flat source file
kita-herbst.html has no nested Pages file, while the nginx origin maps
the route with try_files. The Pages Function in functions/kita/herbst.js
plus its _routes.json entry are the Pages-side mapping.
"""
from __future__ import annotations

import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class KitaPagesRouteTests(unittest.TestCase):
    def test_function_delegates_to_shared_handler(self):
        route = (ROOT / "functions" / "kita" / "herbst.js").read_text(encoding="utf-8")
        self.assertIn("handleKitaPackageRequest", route)
        self.assertIn("../_kita-package.js", route)

    def test_handler_serves_flat_asset_at_canonical_route(self):
        handler = (ROOT / "functions" / "_kita-package.js").read_text(encoding="utf-8")
        self.assertIn("ASSETS.fetch", handler)
        self.assertIn("/kita-", handler)
        self.assertIn("status: 200", handler)
        self.assertIn("context.next()", handler)

    def test_winter_function_delegates_to_shared_handler(self):
        route = (ROOT / "functions" / "kita" / "winter.js").read_text(encoding="utf-8")
        self.assertIn("handleKitaPackageRequest", route)
        self.assertIn("../_kita-package.js", route)

    def test_routes_include_kita_package_route(self):
        routes = json.loads((ROOT / "_routes.json").read_text(encoding="utf-8"))
        # Since the unique-visitor census (2026-12-29) the include list is the
        # single splat "/*": wrangler rejects include rules that overlap a
        # splat, so membership is checked as pattern coverage instead.
        def covered(path):
            def matches(pattern):
                return path.startswith(pattern[:-1]) if pattern.endswith("/*") else path == pattern
            return any(matches(p) for p in routes["include"]) and not any(matches(p) for p in routes["exclude"])
        self.assertTrue(covered("/kita/herbst"))
        self.assertTrue(covered("/kita/winter"))
        # The detail guard routes must stay registered.
        self.assertTrue(covered("/detail"))
        self.assertTrue(covered("/en/detail"))

    def test_dockerfile_ships_functions(self):
        dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
        self.assertIn("COPY functions /usr/share/nginx/html/functions", dockerfile)
        self.assertIn("COPY _routes.json /usr/share/nginx/html/_routes.json", dockerfile)


if __name__ == "__main__":
    unittest.main()
