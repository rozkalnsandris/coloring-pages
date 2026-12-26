"""Source-only contract tests for a catalogue-backed SEO sitemap candidate."""

import hashlib
import json
import runpy
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HELPER = ROOT / "tools" / "coloring-pages-sitemap"
ORIGIN = "https://ausmalwiese.de"
CATEGORY_ROUTES = ("tiere", "fahrzeuge", "alphabet", "lernen", "figuren", "jahreszeiten", "essen-natur")
PILOT_TOPIC_ROUTES = ("herbst", "halloween", "weihnachten", "winter", "advent", "sommer", "fruehling", "ostern", "blumen", "sport", "einhoerner", "dinosaurier", "bauernhof", "obst", "gemuese", "meerestiere", "weltraum", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge", "deutschland", "babys", "maerchen", "wetter", "einsatzfahrzeuge", "verkehrsmittel", "nikolaus", "kuchen-suesses", "lesen", "schulanfang")
STATIC_PATHS = ["/", "/kita", *(f"/{route}" for route in CATEGORY_ROUTES), *(f"/{route}" for route in PILOT_TOPIC_ROUTES), "/kalender.html"]
STATIC_URLS = [f"{ORIGIN}{path}" for path in STATIC_PATHS]
EN_PATHS = runpy.run_path(str(HELPER))["EN_PATHS"]
STATIC_URLS += [f"{ORIGIN}/en{EN_PATHS.get(path, path)}" for path in STATIC_PATHS]


def entry(activity_id):
    root = f"/media/{activity_id}"
    return {
        "id": activity_id,
        "title": "Malvorlage",
        "thumb": f"{root}/thumb.webp",
        "preview": f"{root}/preview.webp",
        "print": f"{root}/print.png",
    }


def sitemap_urls(xml):
    tree = ET.fromstring(xml)
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    return [loc.text for loc in tree.findall("sm:url/sm:loc", ns)]


IMAGE_NS = "http://www.google.com/schemas/sitemap-image/1.1"
XHTML_NS = "http://www.w3.org/1999/xhtml"
NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9", "image": IMAGE_NS,
      "xhtml": XHTML_NS}


def sitemap_alternates(xml):
    root = ET.fromstring(xml)
    return {
        node.find("sm:loc", NS).text: [
            (link.get("hreflang"), link.get("href"))
            for link in node.findall("xhtml:link", NS)
        ]
        for node in root.findall("sm:url", NS)
    }


def pair_alternates(de_url, en_url):
    return [("de", de_url), ("en", en_url), ("x-default", de_url)]


def sitemap_images(xml):
    root = ET.fromstring(xml)
    return {
        node.find("sm:loc", NS).text: [
            loc.text for loc in node.findall("image:image/image:loc", NS)
        ]
        for node in root.findall("sm:url", NS)
    }


def multi_entry(activity_id, previews):
    activity = entry(activity_id)
    activity["pages"] = [
        {"preview": preview, "print": f"/media/{activity_id}/print-{i}.png"}
        for i, preview in enumerate(previews, 1)
    ]
    return activity


class SitemapGeneratorTests(unittest.TestCase):
    def invoke(self, data=None, *, raw=None, extra_args=(), staged_xml=None):
        with tempfile.TemporaryDirectory() as temp:
            catalogue = Path(temp) / "catalog.json"
            catalogue.write_text(
                json.dumps(data) if raw is None else raw, encoding="utf-8"
            )
            argv = [sys.executable, str(HELPER), "--catalog", str(catalogue), *extra_args]
            if staged_xml is not None:
                candidate = Path(temp) / "candidate.xml"
                candidate.write_bytes(
                    staged_xml.encode("utf-8")
                    if isinstance(staged_xml, str) else staged_xml
                )
                argv.extend(("--verify-sitemap", str(candidate)))
            return subprocess.run(
                argv,
                capture_output=True,
                text=True,
                check=False,
            )

    def test_only_published_ids_plus_verified_static_urls(self):
        result = self.invoke([entry("9912254"), entry("abc-123")])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            sitemap_urls(result.stdout),
            [
                *STATIC_URLS,
                f"{ORIGIN}/detail.html?id=9912254",
                f"{ORIGIN}/detail.html?id=abc-123",
            ],
        )
        self.assertNotIn("<lastmod>", result.stdout)

    def test_english_detail_url_only_with_published_translation(self):
        translated = entry("9912254")
        translated["translations"] = {"en": {"title": "Fox", "artwork": "shared"}}
        withdrawn = entry("1234567")
        withdrawn["translations"] = {"en": None}
        result = self.invoke([translated, withdrawn, entry("abc-123")])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            sitemap_urls(result.stdout),
            [
                *STATIC_URLS,
                f"{ORIGIN}/detail.html?id=1234567",
                f"{ORIGIN}/detail.html?id=9912254",
                f"{ORIGIN}/en/detail.html?id=9912254",
                f"{ORIGIN}/detail.html?id=abc-123",
            ],
        )

    def test_hreflang_alternates_for_static_and_translated_pairs(self):
        translated = entry("9912254")
        translated["translations"] = {"en": {"title": "Fox", "artwork": "shared"}}
        result = self.invoke([translated, entry("abc-123")])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f'xmlns:xhtml="{XHTML_NS}"', result.stdout)
        alternates = sitemap_alternates(result.stdout)
        for path in STATIC_PATHS:
            en_url = f"{ORIGIN}/en{EN_PATHS.get(path, path)}"
            expected = pair_alternates(f"{ORIGIN}{path}", en_url)
            self.assertEqual(alternates[f"{ORIGIN}{path}"], expected)
            self.assertEqual(alternates[en_url], expected)
        de_detail = f"{ORIGIN}/detail.html?id=9912254"
        en_detail = f"{ORIGIN}/en/detail.html?id=9912254"
        expected = pair_alternates(de_detail, en_detail)
        self.assertEqual(alternates[de_detail], expected)
        self.assertEqual(alternates[en_detail], expected)
        # Untranslated activities have no pair and no alternates.
        self.assertEqual(alternates[f"{ORIGIN}/detail.html?id=abc-123"], [])
        images = sitemap_images(result.stdout)
        self.assertEqual(images[en_detail], images[de_detail])
        self.assertEqual(images[de_detail], [ORIGIN + translated["preview"]])

    def test_exact_catalogue_snapshot_hash_accepts_current_bytes(self):
        catalog = [entry("9912254"), entry("1234567")]
        raw = json.dumps(catalog)
        expected = hashlib.sha256(raw.encode("utf-8")).hexdigest()
        result = self.invoke(
            catalog, extra_args=("--expected-catalog-sha256", expected)
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(sitemap_urls(result.stdout)), len(STATIC_URLS) + 2)

    def test_catalogue_snapshot_mismatch_fails_without_output(self):
        catalog = [entry("9912254")]
        result = self.invoke(
            catalog, extra_args=("--expected-catalog-sha256", "0" * 64)
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn("SITEMAP_ERROR: catalogue SHA-256 does not match", result.stderr)

    def test_malformed_expected_hash_fails_closed(self):
        result = self.invoke(
            [entry("9912254")],
            extra_args=("--expected-catalog-sha256", "NOT-A-DIGEST"),
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn("SITEMAP_ERROR: expected catalogue SHA-256", result.stderr)

    def test_optional_hash_keeps_original_read_only_usage_compatible(self):
        result = self.invoke([entry("9912254")])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(sitemap_urls(result.stdout)), len(STATIC_URLS) + 1)

    def test_verify_exact_candidate_has_no_output_and_no_write(self):
        items = [entry("9912254"), entry("1234567")]
        candidate = self.invoke(items)
        self.assertEqual(candidate.returncode, 0)
        expected = hashlib.sha256(json.dumps(items).encode("utf-8")).hexdigest()
        verified = self.invoke(
            items,
            extra_args=("--expected-catalog-sha256", expected),
            staged_xml=candidate.stdout,
        )
        self.assertEqual(verified.returncode, 0, verified.stderr)
        self.assertEqual(verified.stdout, "")
        self.assertEqual(verified.stderr, "")

    def test_verify_rejects_tampered_truncated_and_extra_xml(self):
        items = [entry("9912254")]
        output = self.invoke(items).stdout
        expected = hashlib.sha256(json.dumps(items).encode("utf-8")).hexdigest()
        for candidate in (
            output.replace("9912254", "1234567"),
            output[:-1],
            output + "\n",
            b"",
        ):
            with self.subTest(candidate=candidate[:36]):
                verified = self.invoke(
                    items,
                    extra_args=("--expected-catalog-sha256", expected),
                    staged_xml=candidate,
                )
                self.assertNotEqual(verified.returncode, 0)
                self.assertEqual(verified.stdout, "")
                self.assertIn("SITEMAP_ERROR: candidate sitemap differs", verified.stderr)

    def test_verify_requires_catalogue_snapshot_binding(self):
        items = [entry("9912254")]
        output = self.invoke(items).stdout
        verified = self.invoke(items, staged_xml=output)
        self.assertNotEqual(verified.returncode, 0)
        self.assertEqual(verified.stdout, "")
        self.assertIn("SITEMAP_ERROR: sitemap verification requires", verified.stderr)

    def test_verify_refuses_stale_catalogue_hash_even_with_current_candidate(self):
        items = [entry("9912254")]
        output = self.invoke(items).stdout
        verified = self.invoke(
            items,
            extra_args=("--expected-catalog-sha256", "0" * 64),
            staged_xml=output,
        )
        self.assertNotEqual(verified.returncode, 0)
        self.assertEqual(verified.stdout, "")
        self.assertIn("SITEMAP_ERROR: catalogue SHA-256 does not match", verified.stderr)

    def test_verify_missing_candidate_fails_closed(self):
        items = [entry("9912254")]
        expected = hashlib.sha256(json.dumps(items).encode("utf-8")).hexdigest()
        verified = self.invoke(
            items,
            extra_args=(
                "--expected-catalog-sha256", expected,
                "--verify-sitemap", "/nonexistent/coloring-pages-sitemap.xml",
            ),
        )
        self.assertNotEqual(verified.returncode, 0)
        self.assertEqual(verified.stdout, "")
        self.assertIn("SITEMAP_ERROR", verified.stderr)

    def test_multi_page_activity_is_one_url(self):
        activity = entry("1234567")
        activity["pages"] = [
            {"preview": "/media/1234567/preview-1.webp", "print": "/media/1234567/print-1.png"},
            {"preview": "/media/1234567/preview-2.webp", "print": "/media/1234567/print-2.png"},
        ]
        result = self.invoke([activity])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            sitemap_urls(result.stdout),
            [*STATIC_URLS, f"{ORIGIN}/detail.html?id=1234567"],
        )

    def test_image_namespace_and_single_page_preview_only(self):
        item = entry("abc-123")
        result = self.invoke([item])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f'xmlns:image="{IMAGE_NS}"', result.stdout)
        images = sitemap_images(result.stdout)
        self.assertEqual(list(images), STATIC_URLS + [f"{ORIGIN}/detail.html?id=abc-123"])
        self.assertTrue(all(not images[url] for url in STATIC_URLS))
        self.assertEqual(images[f"{ORIGIN}/detail.html?id=abc-123"],
                         [ORIGIN + item["preview"]])
        self.assertNotIn("thumb.webp", result.stdout)
        self.assertNotIn("print.png", result.stdout)

    def test_multi_page_order_dedup_and_compatibility_alias_exclusion(self):
        root = "/media/1234567"
        p1 = root + "/preview-1.webp"
        p2 = root + "/preview-2-" + "a" * 64 + ".webp"
        item = multi_entry("1234567", [p1, p2])
        # The detail UI uses pages, not this unused top-level alias.
        item["preview"] = root + "/preview.webp"
        result = self.invoke([item, entry("0000001")])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(sitemap_images(result.stdout)[f"{ORIGIN}/detail.html?id=1234567"],
                         [ORIGIN + p1, ORIGIN + p2])
        self.assertEqual(sitemap_urls(result.stdout),
                         STATIC_URLS + [f"{ORIGIN}/detail.html?id=0000001",
                                        f"{ORIGIN}/detail.html?id=1234567"])
        self.assertEqual(result.stdout, self.invoke([entry("0000001"), item]).stdout)

    def test_versioned_indexed_preview_order_and_binding(self):
        generate = runpy.run_path(str(HELPER))["generate_sitemap"]
        for count in (2, 3, 12):
            for changed in {1, (count + 1) // 2, count}:
                root = "/media/0123456/"
                previews = [
                    root + f"preview-{i}" + ("-" + "a" * 64 if i == changed else "") + ".webp"
                    for i in range(1, count + 1)
                ]
                item = multi_entry("0123456", previews)
                url = f"{ORIGIN}/detail.html?id=0123456"
                self.assertEqual(sitemap_images(generate([item]))[url],
                                 [ORIGIN + p for p in previews])
                for wrong in (
                    previews[changed-1].replace(f"preview-{changed}-", "preview-13-"),
                    previews[changed-1].replace("0123456", "1234567"),
                    ORIGIN + previews[changed-1],
                    previews[changed-1].replace("a" * 64, "A" * 64),
                    previews[changed-1] + "?x=1",
                ):
                    broken = previews.copy()
                    broken[changed-1] = wrong
                    with self.assertRaises(ValueError):
                        generate([multi_entry("0123456", broken)])
                with self.assertRaises(ValueError):
                    generate([multi_entry("0123456", list(reversed(previews)))])
        root = "/media/0123456/"
        with self.assertRaises(ValueError):
            generate([multi_entry("0123456", [root + "preview-1.webp", root + "preview-1.webp"])])

    def test_exact_content_addressed_preview_and_absolute_url(self):
        item = entry("farben-zuordnen-001")
        item["preview"] = (ORIGIN + "/media/farben-zuordnen-001/preview-"
                           "0cf1d9637d6ff115d9776f96a1f887adc51b3d804411aad6d1e9c717ba78e19d.webp")
        result = self.invoke([item])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(sitemap_images(result.stdout)[f"{ORIGIN}/detail.html?id=farben-zuordnen-001"],
                         [item["preview"]])

    def test_unsafe_preview_values_fail_closed(self):
        root = "/media/1234567/"
        for value in (
            None, 17, "", " ", "preview.webp",
            root + "thumb.webp", root + "print.png", root + "preview.png",
            root + "preview-0.webp", root + "preview-13.webp",
            root + "preview-123abc.webp", root + "preview-" + "A" * 64 + ".webp",
            root + "preview.webp?x=1", root + "preview.webp#x",
            root + "preview.webp\n", root + "../1234567/preview.webp",
            root + "%2e%2e/1234567/preview.webp", root + "%2fpreview.webp",
            root + "\\preview.webp", root + "/preview.webp",
            "/media/7654321/preview.webp", "/originals/1234567/preview.webp",
            "//ausmalwiese.de" + root + "preview.webp",
            "http://ausmalwiese.de" + root + "preview.webp",
            "https://evil.example" + root + "preview.webp",
            "https://ausmalwiese.de.evil.example" + root + "preview.webp",
            "https://ausmalwiese.de:443" + root + "preview.webp",
            "https://user@ausmalwiese.de" + root + "preview.webp",
        ):
            with self.subTest(value=value):
                item = entry("1234567")
                item["preview"] = value
                result = self.invoke([entry("0000001"), item])
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
                self.assertIn("SITEMAP_ERROR", result.stderr)
                item = multi_entry("1234567", [root + "preview-1.webp", value])
                result = self.invoke([item])
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")

    def test_verify_candidate_rejects_modified_image_with_same_page_urls(self):
        item = entry("1234567")
        output = self.invoke([item]).stdout
        expected = hashlib.sha256(json.dumps([item]).encode("utf-8")).hexdigest()
        candidate = output.replace("preview.webp", "preview-1.webp")
        self.assertEqual(sitemap_urls(output), sitemap_urls(candidate))
        result = self.invoke([item], extra_args=("--expected-catalog-sha256", expected),
                             staged_xml=candidate)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")

    def test_url_image_and_byte_limits(self):
        # Exercise the actual limits without producing a large on-disk fixture.
        namespace = runpy.run_path(str(HELPER))
        generate = namespace["generate_sitemap"]
        limits = generate.__globals__
        root = "/media/1234567/"
        item = multi_entry("1234567", [
            root + f"preview-{i:064x}.webp" for i in range(1001)
        ])
        with self.assertRaisesRegex(ValueError, "image sitemap limit"):
            generate([item])
        item["pages"].pop()
        self.assertEqual(len(sitemap_images(generate([item]))[f"{ORIGIN}/detail.html?id=1234567"]), 1000)
        with self.assertRaisesRegex(ValueError, "URL limit"):
            generate([None] * (limits["MAX_URLS"] - len(STATIC_URLS) + 1))
        sample = [entry("1234567")]
        exact = len(generate(sample).encode("utf-8"))
        limits["MAX_BYTES"] = exact
        self.assertEqual(len(generate(sample).encode("utf-8")), exact)
        limits["MAX_BYTES"] = exact - 1
        with self.assertRaisesRegex(ValueError, "size limit"):
            generate(sample)

    def test_invalid_catalogue_never_emits_partial_sitemap(self):
        cases = [
            [entry("1234567"), entry("1234567")],
            [entry("1234567"), entry("bad&item")],
            [entry("1234567"), {"id": "7654321", "title": "Not renderable"}],
            {"items": [entry("1234567")]},
        ]
        for case in cases:
            with self.subTest(case=case):
                result = self.invoke(case)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
                self.assertIn("SITEMAP_ERROR", result.stderr)

    def test_bad_json_never_emits_partial_sitemap(self):
        result = self.invoke(raw="[broken")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")

    def test_empty_catalogue_keeps_only_home_and_kita(self):
        result = self.invoke([])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(sitemap_urls(result.stdout), STATIC_URLS)


if __name__ == "__main__":
    unittest.main()
