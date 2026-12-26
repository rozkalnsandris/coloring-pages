"""Source-side sitemap host-handoff pin and non-authority contract."""

import hashlib
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "deploy/sitemap-publication-handoff-v1.json"
HELPER = ROOT / "tools/coloring-pages-sitemap"
DOC = ROOT / "docs/SITEMAP_PUBLISHER_HANDOFF_V1.md"


class SitemapPublisherHandoffTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.contract = json.loads(CONTRACT.read_text(encoding="utf-8"))

    def test_handoff_source_is_pinned_to_exact_git_blob(self):
        cfg = self.contract
        self.assertEqual(cfg["schema"], "rozkalns.coloring-pages.sitemap-publisher-handoff.v1")
        self.assertEqual(cfg["status"], "source-only-advisory-not-host-authority")
        self.assertEqual(cfg["consumer_repository"], "rozkalnsandris/coloring-pages")
        self.assertEqual(cfg["host_owner_repository"], "rozkalnsandris/RPi5_main")
        self.assertEqual(cfg["generator"]["source_path"], "tools/coloring-pages-sitemap")
        data = HELPER.read_bytes()
        git_blob = hashlib.sha1(
            b"blob " + str(len(data)).encode("ascii") + b"\x00" + data
        ).hexdigest()
        self.assertEqual(cfg["generator"]["git_blob_sha1"], git_blob)
        self.assertFalse(cfg["generator"]["writes_files"])

    def test_generator_invocation_is_read_only_and_snapshot_bound(self):
        generator = self.contract["generator"]
        self.assertEqual(
            (generator["input_argument"], generator["snapshot_argument"],
             generator["candidate_verify_argument"]),
            ("--catalog", "--expected-catalog-sha256", "--verify-sitemap"),
        )
        source = HELPER.read_text(encoding="utf-8")
        self.assertIn("hashlib.sha256(catalog_bytes).hexdigest()", source)
        self.assertIn("candidate.read(len(expected_xml) + 1)", source)
        self.assertEqual(
            self.contract["static_urls"],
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

    def test_handoff_grants_no_production_authority(self):
        self.assertEqual(
            set(self.contract["authority"]),
            {
                "allows_host_operator_install",
                "allows_content_publication",
                "allows_application_deploy",
                "allows_scheduling",
                "allows_host_permission_changes",
                "allows_cloudflare_or_search_console_changes",
            },
        )
        self.assertTrue(all(value is False for value in self.contract["authority"].values()))
        self.assertNotIn("command", self.contract)
        self.assertNotIn("host_command", self.contract)

    def test_requires_shared_lock_and_production_reverification(self):
        requirements = self.contract["publisher_requirements"]
        self.assertEqual(len(requirements), len(set(requirements)))
        for required in (
            "pin-and-verify-exact-generator-Git-blob",
            "reuse-existing-Drive-ingest-advisory-lock-with-same-inode",
            "exclude-any-other-catalogue-writer-before-publication",
            "validate-exact-image-namespace-and-preview-set",
            "verify-candidate-XML-byte-for-byte-under-held-lock",
            "atomic-same-directory-replace-and-fsync",
            "fail-closed-no-retry-no-rollback-after-mutation",
        ):
            self.assertIn(required, requirements)
        docs = DOC.read_text(encoding="utf-8")
        self.assertIn(self.contract["generator"]["git_blob_sha1"], docs)
        self.assertIn("EVIDENCE_MISSING", docs)
        self.assertIn("advisory", docs)
        self.assertIn("owner LIVE gate", docs)
        self.assertIn("SITEMAP_PUBLISHER_HANDOFF_V1", (ROOT / "docs/SEO_PREFLIGHT_V1.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
