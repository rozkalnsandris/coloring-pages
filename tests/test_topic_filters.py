"""Homepage compact topic-filter contract."""
import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TopicFilterTests(unittest.TestCase):
    def test_topic_registry_is_unique_and_keeps_requested_core_topics(self):
        registry = json.loads((ROOT / "metadata/topics.json").read_text(encoding="utf-8"))
        self.assertEqual(registry["schema"], "rozkalns.coloring-pages.topics.v1")
        ids = [item["id"] for item in registry["topics"]]
        self.assertEqual(len(ids), len(set(ids)))
        for expected in ("winter", "fasching", "fruehling", "ostern", "muttertag", "sommer",
                         "halloween", "obst", "gemuese", "dinosaurier", "bauernhof", "weltraum",
                         "blumen", "meerestiere", "sport", "einhoerner"):
            self.assertIn(expected, ids)
        seasonal = [item for item in registry["topics"] if item["kind"] == "seasonal"]
        self.assertTrue(seasonal)
        for item in seasonal:
            self.assertRegex(item["active_from"], r"^\d{2}-\d{2}$")
            self.assertRegex(item["active_to"], r"^\d{2}-\d{2}$")

    def test_homepage_has_one_unified_gallery_filter_panel(self):
        page = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertEqual(page.count("data-gallery-filter-panel"), 1)
        self.assertEqual(page.count("data-filter-topic"), 1)
        self.assertEqual(page.count("data-reset-all-filters"), 1)
        self.assertIn('<label for="filter-topic">Thema</label>', page)
        self.assertNotIn("data-topic-explorer", page)
        self.assertNotIn("data-topic-list", page)
        self.assertNotIn("data-topic-clear", page)
        self.assertIn('<span data-total-count hidden>0</span>', page)
        self.assertIn('id="gallery-title" tabindex="-1">Malvorlagen</h2>', page)


    def test_homepage_groups_topics_under_native_disclosures(self):
        import re
        from urllib.parse import parse_qs, urlsplit
        page = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn("Was möchtest du ausmalen?", page)
        self.assertIn("Beliebte Themen", page)
        self.assertEqual(page.count('name="category-browser"'), 7)
        groups = dict(re.findall(
            r'<details class="category-group category-group-([^"]+)"[^>]*>(.*?)</details>',
            page, re.S))
        self.assertIn('href="/fahrzeuge" data-filter="fahrzeuge"', groups["vehicles"])
        self.assertIn('href="/alphabet"', groups["learning"])
        self.assertIn('href="/lernen"', groups["learning"])
        self.assertIn('data-static-topic="obst"', groups["food"])
        self.assertIn('data-static-topic="gemuese"', groups["food"])
        self.assertIn('data-category-ids="tiere"', page)
        self.assertIn('data-category-ids="figuren"', page)
        self.assertIn('data-category-ids="jahreszeiten"', page)
        self.assertIn('data-category-ids="alphabet lernen"', page)
        self.assertIn('data-static-topic="herbst"', page)
        self.assertIn('<a href="/herbst"><span class="category-subtopic-icon" aria-hidden="true">🍂</span><span class="category-subtopic-label">Herbst</span></a>', page)
        links = re.findall(r'href="([^"]+)" data-browse-topic="([^"]+)"', page)
        self.assertEqual({topic for _, topic in links}, set())
        for static_slug in ("obst", "gemuese", "bauernhof", "weltraum"):
            self.assertIn(f'data-static-topic="{static_slug}"', page)
            self.assertIn(f'<a href="/{static_slug}">', page)
        self.assertIn('data-static-topic="blumen"', page)
        self.assertIn('<a href="/blumen">', page)
        for href, topic in links:
            self.assertEqual(parse_qs(urlsplit(href).query), {"topic": [topic]})
            self.assertEqual(urlsplit(href).fragment, "")
        self.assertIn("js/category-topic-discovery.js?v=", page)
        version = hashlib.sha256((ROOT / "css/home-discovery.css").read_bytes()).hexdigest()[:16]
        self.assertIn(f"css/home-discovery.css?v={version}", page)

    def test_public_filters_use_explicit_category_memberships(self):
        home = (ROOT / "js/app.js").read_text(encoding="utf-8")
        landing = (ROOT / "js/category.js").read_text(encoding="utf-8")
        self.assertIn("function entryCategoryIds(entry)", home)
        self.assertIn("entries.map(entryCategoryIds)", home)
        self.assertIn("categories.includes(activeCategory)", home)
        self.assertIn("entryCategoryIds(entry).join", home)
        self.assertIn("function entryCategoryIds(entry)", landing)
        self.assertIn("entryCategoryIds(entry).includes(category)", landing)
        self.assertNotIn("if (entry.category === category)", landing)

    def test_runtime_prefers_explicit_topics_and_keeps_legacy_fallback(self):
        source = (ROOT / "js/app.js").read_text(encoding="utf-8")
        self.assertIn('fetch("/topics.json"', source)
        self.assertIn("Array.isArray(entry?.topics)", source)
        self.assertIn("topic.legacy_terms.some", source)
        self.assertIn('button.setAttribute("aria-pressed"', source)
        self.assertIn("matchesTopic", source)
        self.assertIn('new Set(["obst", "gemuese", "blumen", "bauernhof"])', source)
        self.assertIn("collectionTopics.has(topicId)", source)
        self.assertIn('new URLSearchParams(location.search).get("topic")', source)
        self.assertIn('url.searchParams.set("topic", activeTopic)', source)
        self.assertIn(r'const match = /^(\d{2})-(\d{2})$/.exec', source)
        self.assertNotIn(r'const match = /^(\\d{2})-(\\d{2})$/.exec', source)

    def test_public_topic_filters_match_each_explicit_membership(self):
        # A page with two canonical topics must appear once under either filter.
        home = (ROOT / "js/app.js").read_text(encoding="utf-8")
        landing = (ROOT / "js/category.js").read_text(encoding="utf-8")
        self.assertIn("new Set(entry.topics.map", home)
        self.assertIn("entryTopicIds(entry).forEach", home)
        self.assertIn("topicValues.includes(activeTopic)", home)
        self.assertIn("new Set(entry.topics.map", landing)
        self.assertIn("entryTopicIds(entry).forEach", landing)
        self.assertIn("entryTopicIds(entry).includes(activeTopic.id)", landing)

    def test_topic_chips_keep_mobile_touch_targets_and_horizontal_scroll(self):
        css = (ROOT / "css/app.css").read_text(encoding="utf-8")
        self.assertIn(".topic-chip", css)
        self.assertIn("min-height: 48px", css)
        self.assertIn("overflow-x: auto", css)
        self.assertIn("scroll-snap-type: x proximity", css)
        home_css = (ROOT / "css/home-discovery.css").read_text(encoding="utf-8")
        self.assertIn(".category-subtopics a", home_css)
        self.assertIn("min-height: 44px", home_css)
        self.assertIn("focus-visible", home_css)

    def test_category_landings_share_one_native_filter_panel(self):
        source = (ROOT / "js/category.js").read_text(encoding="utf-8")
        shared = (ROOT / "js/gallery-filter-panel.js").read_text(encoding="utf-8")
        self.assertIn("categoryTopicCandidates", source)
        self.assertIn("ensureCategoryTopicFilter", source)
        self.assertIn("renderCategoryEntries", source)
        self.assertIn("AusmalGalleryFilterPanel.mount", source)
        self.assertNotIn("category-topic-strip", source)
        self.assertNotIn("createMetadataSelect(", source)
        self.assertIn('field(idPrefix + "-topic", "Thema"', shared)
        self.assertIn("setResetVisible", shared)

    def test_essen_natur_keeps_exact_curated_topic_scope(self):
        page = (ROOT / "essen-natur.html").read_text(encoding="utf-8")
        self.assertIn(
            'data-category-topics="obst,gemuese,blumen,bauernhof"',
            page,
        )
        source = (ROOT / "js" / "category.js").read_text(encoding="utf-8")
        self.assertIn("if (categoryTopics.size)", source)
        self.assertIn("return [...categoryTopics]", source)

    def test_canonical_category_topics_do_not_create_topic_or_category_facet_urls(self):
        source = (ROOT / "js" / "category.js").read_text(encoding="utf-8")
        self.assertNotIn('searchParams.set("topic"', source)
        self.assertNotIn("searchParams.set('topic'", source)
        self.assertNotIn('searchParams.set("category"', source)
        self.assertNotIn("searchParams.set('category'", source)
        self.assertIn("MAX_CATEGORY_TOPICS = 8", source)
        self.assertIn('category === "jahreszeiten" ? "seasonal" : "evergreen"', source)
        self.assertIn("syncMetadataFilterUrl", source)
        self.assertIn("activeAge", source)
        self.assertIn("activeDifficulty", source)

    def test_shared_gallery_filters_are_mobile_first(self):
        css = (ROOT / "css/metadata-filters.css").read_text(encoding="utf-8")
        self.assertIn(".gallery-filter-panel", css)
        self.assertIn("grid-template-columns: minmax(0, 1fr)", css)
        self.assertIn("min-height: 48px", css)
        self.assertIn("focus-visible", css)

    def test_container_serves_topic_registry(self):
        dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
        self.assertNotIn("COPY metadata/topics.json /usr/share/nginx/html/topics.json", dockerfile)
        self.assertIn("COPY tools/coloring_pages_topics.py /usr/local/bin/coloring_pages_topics.py", dockerfile)
        nginx = (ROOT / "deploy/nginx.conf").read_text(encoding="utf-8")
        self.assertIn("location = /topics.json", nginx)
        self.assertIn("try_files /topics.json =503;", nginx)
        self.assertIn("COPY metadata/topics.json /usr/local/share/coloring-pages/topics.json", dockerfile)


if __name__ == "__main__":
    unittest.main()
