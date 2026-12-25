#!/usr/bin/env python3
"""#592: Chromium real-DOM Hero art/fallback transitions with managed Topics.

Uses only local source + fixed test fixtures; does not access LIVE or create routes.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from qa_responsive_layout_511 import (  # same-directory, reviewed local QA utilities
    CATEGORIES_FIXTURE, assert_inside_viewport, server,
)

ROOT = Path(__file__).resolve().parents[2]
WIDTHS = (320, 390, 412, 720, 721, 768, 1440, 1920)
ART = json.loads(
    (ROOT / "metadata/landing-hero.v1.json").read_text(encoding="utf-8")
)["topics"]["herbst"]
BAUERNHOF_ART = json.loads(
    (ROOT / "metadata/landing-hero.v1.json").read_text(encoding="utf-8")
)["topics"]["bauernhof"]
WEIHNACHTEN_ART = json.loads(
    (ROOT / "metadata/landing-hero.v1.json").read_text(encoding="utf-8")
)["topics"]["weihnachten"]
DINOSAURIER_ART = json.loads(
    (ROOT / "metadata/landing-hero.v1.json").read_text(encoding="utf-8")
)["topics"]["dinosaurier"]
WELTRAUM_ART = json.loads(
    (ROOT / "metadata/landing-hero.v1.json").read_text(encoding="utf-8")
)["topics"]["weltraum"]
BLUMEN_ART = json.loads(
    (ROOT / "metadata/landing-hero.v1.json").read_text(encoding="utf-8")
)["topics"]["blumen"]
MEERESTIERE_ART = json.loads(
    (ROOT / "metadata/landing-hero.v1.json").read_text(encoding="utf-8")
)["topics"]["meerestiere"]
SPORT_ART = json.loads(
    (ROOT / "metadata/landing-hero.v1.json").read_text(encoding="utf-8")
)["topics"]["sport"]
EINHOERNER_ART = json.loads(
    (ROOT / "metadata/landing-hero.v1.json").read_text(encoding="utf-8")
)["topics"]["einhoerner"]
WINTER_ART = json.loads(
    (ROOT / "metadata/landing-hero.v1.json").read_text(encoding="utf-8")
)["topics"]["winter"]
ADVENT_ART = json.loads(
    (ROOT / "metadata/landing-hero.v1.json").read_text(encoding="utf-8")
)["topics"]["advent"]
OBST_ART = json.loads(
    (ROOT / "metadata/landing-hero.v1.json").read_text(encoding="utf-8")
)["topics"]["obst"]
GEMUESE_ART = json.loads(
    (ROOT / "metadata/landing-hero.v1.json").read_text(encoding="utf-8")
)["topics"]["gemuese"]
FASCHING_ART = json.loads(
    (ROOT / "metadata/landing-hero.v1.json").read_text(encoding="utf-8")
)["topics"]["fasching"]
FRUEHLING_ART = json.loads(
    (ROOT / "metadata/landing-hero.v1.json").read_text(encoding="utf-8")
)["topics"]["fruehling"]
OSTERN_ART = json.loads(
    (ROOT / "metadata/landing-hero.v1.json").read_text(encoding="utf-8")
)["topics"]["ostern"]
MUTTERTAG_ART = json.loads(
    (ROOT / "metadata/landing-hero.v1.json").read_text(encoding="utf-8")
)["topics"]["muttertag"]
SOMMER_ART = json.loads(
    (ROOT / "metadata/landing-hero.v1.json").read_text(encoding="utf-8")
)["topics"]["sommer"]
HALLOWEEN_ART = json.loads(
    (ROOT / "metadata/landing-hero.v1.json").read_text(encoding="utf-8")
)["topics"]["halloween"]
TOPICS = {
    "schema": "rozkalns.coloring-pages.topics.v2",
    "revision": 1,
    "topics": [
        {"id": "herbst", "label": "Herbst", "icon": "🍂",
         "kind": "evergreen", "legacy_terms": []},
        {"id": "bauernhof", "label": "Bauernhof", "icon": "🚜",
         "kind": "evergreen", "legacy_terms": []},
        {"id": "blumen", "label": "Blumen", "icon": "🌸",
         "kind": "evergreen", "legacy_terms": []},
        {"id": "meerestiere", "label": "Meerestiere", "icon": "🐠",
         "kind": "evergreen", "legacy_terms": []},
        {"id": "sport", "label": "Sport", "icon": "⚽",
         "kind": "evergreen", "legacy_terms": []},
        {"id": "einhoerner", "label": "Einhörner", "icon": "🦄",
         "kind": "evergreen", "legacy_terms": ["einhorn", "einhörner", "einhoerner"]},
        {"id": "winter", "label": "Winter", "icon": "❄️",
         "kind": "seasonal", "active_from": "12-01", "active_to": "02-29",
         "legacy_terms": ["winter", "schnee", "schneemann", "schneeflocke"]},
        {"id": "advent", "label": "Advent", "icon": "🕯️",
         "kind": "seasonal", "active_from": "11-20", "active_to": "12-24",
         "legacy_terms": ["advent", "adventskranz", "kerze", "kerzen"]},
        {"id": "obst", "label": "Obst", "icon": "🍎",
         "kind": "evergreen", "legacy_terms": ["obst", "apfel", "birne", "erdbeere"]},
        {"id": "gemuese", "label": "Gemüse", "icon": "🥕",
         "kind": "evergreen", "legacy_terms": ["gemüse", "gemuese", "karotte", "tomate", "brokkoli"]},
        {"id": "fasching", "label": "Fasching", "icon": "🎭",
         "kind": "seasonal", "active_from": "02-01", "active_to": "03-15",
         "legacy_terms": ["fasching", "karneval", "clown", "kostüm", "kostuem"]},
        {"id": "fruehling", "label": "Frühling", "icon": "🌷",
         "kind": "seasonal", "active_from": "03-01", "active_to": "05-31",
         "legacy_terms": ["frühling", "fruehling", "blüte", "bluete", "tulpe"]},
        {"id": "ostern", "label": "Ostern", "icon": "🐰",
         "kind": "seasonal", "active_from": "03-15", "active_to": "04-30",
         "legacy_terms": ["ostern", "osterhase", "osterei", "ostereier"]},
        {"id": "muttertag", "label": "Muttertag", "icon": "💐",
         "kind": "seasonal", "active_from": "05-01", "active_to": "05-15",
         "legacy_terms": ["muttertag", "mama", "mutter"]},
        {"id": "sommer", "label": "Sommer", "icon": "☀️",
         "kind": "seasonal", "active_from": "06-01", "active_to": "08-31",
         "legacy_terms": ["sommer", "sonne", "strand", "urlaub"]},
        {"id": "halloween", "label": "Halloween", "icon": "🎃",
         "kind": "seasonal", "active_from": "09-15", "active_to": "10-31",
         "legacy_terms": ["halloween", "kürbis", "kuerbis", "gespenst", "geist", "hexe", "fledermaus", "spinne", "monster"]},
        {"id": "weltraum", "label": "Weltraum", "icon": "🚀",
         "kind": "evergreen", "legacy_terms": []},
        {"id": "dinosaurier", "label": "Dinosaurier", "icon": "🦖",
         "kind": "evergreen", "legacy_terms": []},
        {"id": "weihnachten", "label": "Weihnachten", "icon": "🎄",
         "kind": "seasonal", "active_from": "11-20", "active_to": "12-26",
         "legacy_terms": []},
        {"id": "einsatzfahrzeuge", "label": "Einsatzfahrzeuge", "icon": "🎶",
         "kind": "evergreen", "legacy_terms": []},
        {"id": "maerchen-abenteuer", "label": "Märchen & Abenteuer",
         "icon": "📚", "kind": "evergreen", "legacy_terms": []},
    ],
}
CATALOG = [
    {"id": "hero-qa-herbst", "title": "Herbst-Motiv", "category": "jahreszeiten",
     "age": "3-6", "difficulty": "easy", "topics": ["herbst"],
     "thumb": "/assets/favicon.svg", "print": "/media/hero-qa-herbst/print.png"},
    {"id": "hero-qa-bauernhof", "title": "Bauernhof-Motiv", "category": "tiere",
     "age": "3-6", "difficulty": "easy", "topics": ["bauernhof"],
     "thumb": "/assets/favicon.svg", "print": "/media/hero-qa-bauernhof/print.png"},
    {"id": "hero-qa-blumen", "title": "Blumen-Motiv", "category": "natur",
     "age": "3-6", "difficulty": "easy", "topics": ["blumen"],
     "thumb": "/assets/favicon.svg", "print": "/media/hero-qa-blumen/print.png"},
    {"id": "hero-qa-meerestiere", "title": "Meerestiere-Motiv", "category": "tiere",
     "age": "3-6", "difficulty": "easy", "topics": ["meerestiere"],
     "thumb": "/assets/favicon.svg", "print": "/media/hero-qa-meerestiere/print.png"},
    {"id": "hero-qa-sport", "title": "Sport-Motiv", "category": "figuren",
     "age": "3-6", "difficulty": "easy", "topics": ["sport"],
     "thumb": "/assets/favicon.svg", "print": "/media/hero-qa-sport/print.png"},
    {"id": "hero-qa-einhoerner", "title": "Einhörner-Motiv", "category": "figuren",
     "age": "3-6", "difficulty": "easy", "topics": ["einhoerner"],
     "thumb": "/assets/favicon.svg", "print": "/media/hero-qa-einhoerner/print.png"},
    {"id": "hero-qa-winter", "title": "Winter-Motiv", "category": "jahreszeiten",
     "age": "3-6", "difficulty": "easy", "topics": ["winter"],
     "thumb": "/assets/favicon.svg", "print": "/media/hero-qa-winter/print.png"},
    {"id": "hero-qa-advent", "title": "Advent-Motiv", "category": "jahreszeiten",
     "age": "3-6", "difficulty": "easy", "topics": ["advent"],
     "thumb": "/assets/favicon.svg", "print": "/media/hero-qa-advent/print.png"},
    {"id": "6450001", "title": "Obst-Motiv", "category": "lernen",
     "age": "3-6", "difficulty": "easy", "topics": ["obst"],
     "thumb": "/assets/favicon.svg", "print": "/media/6450001/print.png"},
    {"id": "6470001", "title": "Gemüse-Motiv", "category": "lernen",
     "age": "3-6", "difficulty": "easy", "topics": ["gemuese"],
     "thumb": "/assets/favicon.svg", "print": "/media/6470001/print.png"},
    {"id": "6490001", "title": "Fasching-Motiv", "category": "jahreszeiten",
     "age": "3-6", "difficulty": "easy", "topics": ["fasching"],
     "thumb": "/assets/favicon.svg", "print": "/media/6490001/print.png"},
    {"id": "6510001", "title": "Frühling-Motiv", "category": "jahreszeiten",
     "age": "3-6", "difficulty": "easy", "topics": ["fruehling"],
     "thumb": "/assets/favicon.svg", "print": "/media/6510001/print.png"},
    {"id": "6530001", "title": "Ostern-Motiv", "category": "jahreszeiten",
     "age": "3-6", "difficulty": "easy", "topics": ["ostern"],
     "thumb": "/assets/favicon.svg", "print": "/media/6530001/print.png"},
    {"id": "6550001", "title": "Muttertag-Motiv", "category": "jahreszeiten",
     "age": "3-6", "difficulty": "easy", "topics": ["muttertag"],
     "thumb": "/assets/favicon.svg", "print": "/media/6550001/print.png"},
    {"id": "6570001", "title": "Sommer-Motiv", "category": "jahreszeiten",
     "age": "3-6", "difficulty": "easy", "topics": ["sommer"],
     "thumb": "/assets/favicon.svg", "print": "/media/6570001/print.png"},
    {"id": "7050001", "title": "Halloween-Motiv", "category": "jahreszeiten",
     "age": "3-6", "difficulty": "easy", "topics": ["halloween"],
     "thumb": "/assets/favicon.svg", "print": "/media/7050001/print.png"},
    {"id": "hero-qa-weltraum", "title": "Weltraum-Motiv", "category": "figuren",
     "age": "3-6", "difficulty": "easy", "topics": ["weltraum"],
     "thumb": "/assets/favicon.svg", "print": "/media/hero-qa-weltraum/print.png"},
    {"id": "hero-qa-dinosaurier", "title": "Dinosaurier-Motiv", "category": "tiere",
     "age": "3-6", "difficulty": "easy", "topics": ["dinosaurier"],
     "thumb": "/assets/favicon.svg", "print": "/media/hero-qa-dinosaurier/print.png"},
    {"id": "hero-qa-weihnachten", "title": "Weihnachten-Motiv", "category": "jahreszeiten",
     "age": "3-6", "difficulty": "easy", "topics": ["weihnachten"],
     "thumb": "/assets/favicon.svg", "print": "/media/hero-qa-weihnachten/print.png"},
    {"id": "hero-qa-einsatzfahrzeuge", "title": "Einsatzfahrzeuge-Motiv", "category": "figuren",
     "age": "3-6", "difficulty": "easy", "topics": ["einsatzfahrzeuge"],
     "thumb": "/assets/favicon.svg", "print": "/media/hero-qa-einsatzfahrzeuge/print.png"},
    {"id": "hero-qa-maerchen", "title": "Märchen-Motiv", "category": "figuren",
     "age": "3-6", "difficulty": "easy", "topics": ["maerchen-abenteuer"],
     "thumb": "/assets/favicon.svg", "print": "/media/hero-qa-maerchen/print.png"},
]


def art_overlaps_title(page) -> bool:
    # Measure both rects in one evaluate: two bounding_box() calls can run
    # at different scroll offsets while a smooth scrollIntoView animation
    # from the topic change is still settling, which fakes an overlap.
    return page.evaluate(
        """() => {
          const title = document.querySelector('[data-focused-topic-title]');
          const art = document.querySelector('[data-focused-topic-art] img');
          if (!title || !art) return true;
          const t = title.getBoundingClientRect();
          const a = art.getBoundingClientRect();
          return a.y < t.y + t.height - 1;
        }"""
    )


def topic_control(page):
    button = page.locator("[data-topic-picker-button]")
    if button.count() and button.is_visible():
        return button
    return page.locator("[data-filter-topic]")


def choose_topic(page, value: str) -> None:
    button = page.locator("[data-topic-picker-button]")
    if button.count() and button.is_visible():
        button.click()
        page.locator(f'[data-topic-picker-value="{value}"]').click()
    else:
        page.locator("[data-filter-topic]").select_option(value)


def wait_title(page, expected: str) -> None:
    page.wait_for_function(
        "(expected) => document.querySelector('[data-focused-topic-title]')"
        "?.textContent.trim() === expected", arg=expected,
    )


def assert_layout(page, width: int, state: str) -> None:
    actual = page.evaluate(
        """() => ({
          width: innerWidth,
          html: document.documentElement.scrollWidth,
          body: document.body.scrollWidth,
        })"""
    )
    if (actual["width"] != width or actual["html"] > width + 1
            or actual["body"] > width + 1):
        raise AssertionError(f"{width}px {state}: horizontal overflow {actual}")
    assert_inside_viewport(page, "[data-focused-topic-hero]", width)
    if page.locator("main h1:visible").count() != 1:
        raise AssertionError(f"{width}px {state}: expected one visible main H1")
    if page.locator("[data-filter-topic]").count() != 1:
        raise AssertionError(f"{width}px {state}: duplicate Topic selector")


def assert_reviewed_herbst(page, width: int) -> None:
    wait_title(page, "Herbst Ausmalbilder")
    image = page.locator("[data-focused-topic-art] img")
    page.wait_for_function(
        """() => {
          const img = document.querySelector('[data-focused-topic-art] img');
          return img && img.complete && img.naturalWidth === 1755
            && img.naturalHeight === 896;
        }"""
    )
    hero = page.locator("[data-focused-topic-hero]")
    if not hero.is_visible() or page.locator("#hero").is_visible():
        raise AssertionError(f"{width}px approved Topic Hero missing/duplicated")
    if not hero.evaluate(
        "(node) => node.classList.contains('topic-landing-hero--with-art')"
        " && node.getAttribute('aria-labelledby') === 'focused-topic-title'"
    ):
        raise AssertionError(f"{width}px approved Hero semantics missing")
    if not image.is_visible() or image.count() != 1:
        raise AssertionError(f"{width}px approved art missing/duplicated")
    if (image.get_attribute("src") != ART["image"]
            or image.get_attribute("alt") != ART["alt"]
            or image.get_attribute("width") != str(ART["width"])
            or image.get_attribute("height") != str(ART["height"])):
        raise AssertionError(f"{width}px image attributes differ from approved art")
    intro = page.locator("[data-focused-topic-intro]")
    if not intro.is_visible() or intro.inner_text() != ART["intro"]:
        raise AssertionError(f"{width}px reviewed Herbst intro missing")
    if (page.locator("[data-focused-topic-breadcrumb]").inner_text()
            != "Herbst"):
        raise AssertionError(f"{width}px Herbst breadcrumb incorrect")
    if page.locator("[data-filter-topic]").input_value() != "herbst":
        raise AssertionError(f"{width}px selector lost managed Herbst state")
    if page.locator(".header-search").get_attribute("href") != "/#hero":
        raise AssertionError(f"{width}px header search must return to home")
    assert_inside_viewport(
        page, "[data-focused-topic-hero], [data-focused-topic-art], "
        "[data-focused-topic-art] img", width,
    )
    if width <= 720:
        if art_overlaps_title(page):
            raise AssertionError(f"{width}px art overlaps mobile H1")
    assert_layout(page, width, "herbst")


def assert_reviewed_bauernhof(page, width: int) -> None:
    wait_title(page, "Bauernhof Ausmalbilder")
    art = BAUERNHOF_ART
    image = page.locator("[data-focused-topic-art] img")
    page.wait_for_function(
        """() => {
          const img = document.querySelector('[data-focused-topic-art] img');
          return img && img.complete && img.naturalWidth === 1755
            && img.naturalHeight === 896;
        }"""
    )
    hero = page.locator("[data-focused-topic-hero]")
    if (not hero.is_visible() or page.locator("#hero").is_visible()
            or image.count() != 1 or not image.is_visible()):
        raise AssertionError(f"{width}px Bauernhof art/hero missing")
    if not hero.evaluate(
        "(node) => node.classList.contains('topic-landing-hero--with-art')"
    ):
        raise AssertionError(f"{width}px Bauernhof missing approved art class")
    for key, expected in (("src", art["image"]), ("alt", art["alt"]),
                          ("width", str(art["width"])),
                          ("height", str(art["height"]))):
        if image.get_attribute(key) != expected:
            raise AssertionError(f"{width}px Bauernhof {key} differs from manifest")
    if (not page.locator("[data-focused-topic-intro]").is_visible()
            or page.locator("[data-focused-topic-intro]").inner_text() != art["intro"]
            or page.locator("[data-focused-topic-breadcrumb]").inner_text() != "Bauernhof"
            or page.locator("[data-filter-topic]").input_value() != "bauernhof"):
        raise AssertionError(f"{width}px Bauernhof intro/breadcrumb/selector mismatch")
    assert_inside_viewport(
        page, "[data-focused-topic-hero], [data-focused-topic-art], "
        "[data-focused-topic-art] img", width,
    )
    if width <= 720:
        if art_overlaps_title(page):
            raise AssertionError(f"{width}px Bauernhof art overlaps mobile heading")
    assert_layout(page, width, "bauernhof")


def assert_reviewed_weihnachten(page, width: int) -> None:
    wait_title(page, "Weihnachten Ausmalbilder")
    art = WEIHNACHTEN_ART
    image = page.locator("[data-focused-topic-art] img")
    page.wait_for_function(
        """() => {
          const img = document.querySelector('[data-focused-topic-art] img');
          return img && img.complete && img.naturalWidth === 1755
            && img.naturalHeight === 896;
        }"""
    )
    hero = page.locator("[data-focused-topic-hero]")
    if (not hero.is_visible() or page.locator("#hero").is_visible()
            or image.count() != 1 or not image.is_visible()):
        raise AssertionError(f"{width}px Weihnachten art/hero missing")
    if not hero.evaluate(
        "(node) => node.classList.contains('topic-landing-hero--with-art')"
    ):
        raise AssertionError(f"{width}px Weihnachten missing approved art class")
    for key, expected in (("src", art["image"]), ("alt", art["alt"]),
                          ("width", str(art["width"])),
                          ("height", str(art["height"]))):
        if image.get_attribute(key) != expected:
            raise AssertionError(f"{width}px Weihnachten {key} differs from manifest")
    if (not page.locator("[data-focused-topic-intro]").is_visible()
            or page.locator("[data-focused-topic-intro]").inner_text() != art["intro"]
            or page.locator("[data-focused-topic-breadcrumb]").inner_text() != "Weihnachten"
            or page.locator("[data-filter-topic]").input_value() != "weihnachten"):
        raise AssertionError(f"{width}px Weihnachten intro/breadcrumb/selector mismatch")
    assert_inside_viewport(
        page, "[data-focused-topic-hero], [data-focused-topic-art], "
        "[data-focused-topic-art] img", width,
    )
    if width <= 720:
        if art_overlaps_title(page):
            raise AssertionError(f"{width}px Weihnachten art overlaps mobile heading")
    assert_layout(page, width, "weihnachten")


def assert_reviewed_dinosaurier(page, width: int) -> None:
    wait_title(page, "Dinosaurier Ausmalbilder")
    art = DINOSAURIER_ART
    image = page.locator("[data-focused-topic-art] img")
    page.wait_for_function(
        """() => {
          const img = document.querySelector('[data-focused-topic-art] img');
          return img && img.complete && img.naturalWidth === 1755
            && img.naturalHeight === 896;
        }"""
    )
    hero = page.locator("[data-focused-topic-hero]")
    if (not hero.is_visible() or page.locator("#hero").is_visible()
            or image.count() != 1 or not image.is_visible()):
        raise AssertionError(f"{width}px Dinosaurier art/hero missing")
    if not hero.evaluate(
        "(node) => node.classList.contains('topic-landing-hero--with-art')"
    ):
        raise AssertionError(f"{width}px Dinosaurier missing approved art class")
    for key, expected in (("src", art["image"]), ("alt", art["alt"]),
                          ("width", str(art["width"])),
                          ("height", str(art["height"]))):
        if image.get_attribute(key) != expected:
            raise AssertionError(f"{width}px Dinosaurier {key} differs from manifest")
    if (not page.locator("[data-focused-topic-intro]").is_visible()
            or page.locator("[data-focused-topic-intro]").inner_text() != art["intro"]
            or page.locator("[data-focused-topic-breadcrumb]").inner_text() != "Dinosaurier"
            or page.locator("[data-filter-topic]").input_value() != "dinosaurier"):
        raise AssertionError(f"{width}px Dinosaurier intro/breadcrumb/selector mismatch")
    assert_inside_viewport(
        page, "[data-focused-topic-hero], [data-focused-topic-art], "
        "[data-focused-topic-art] img", width,
    )
    if width <= 720:
        if art_overlaps_title(page):
            raise AssertionError(f"{width}px Dinosaurier art overlaps mobile heading")
    assert_layout(page, width, "dinosaurier")


def assert_reviewed_weltraum(page, width: int) -> None:
    wait_title(page, "Weltraum Ausmalbilder")
    art = WELTRAUM_ART
    image = page.locator("[data-focused-topic-art] img")
    page.wait_for_function(
        """() => {
          const img = document.querySelector('[data-focused-topic-art] img');
          return img && img.complete && img.naturalWidth === 1755
            && img.naturalHeight === 896;
        }"""
    )
    hero = page.locator("[data-focused-topic-hero]")
    if (not hero.is_visible() or page.locator("#hero").is_visible()
            or image.count() != 1 or not image.is_visible()):
        raise AssertionError(f"{width}px Weltraum art/hero missing")
    if not hero.evaluate(
        "(node) => node.classList.contains('topic-landing-hero--with-art')"
    ):
        raise AssertionError(f"{width}px Weltraum missing approved art class")
    for key, expected in (("src", art["image"]), ("alt", art["alt"]),
                          ("width", str(art["width"])),
                          ("height", str(art["height"]))):
        if image.get_attribute(key) != expected:
            raise AssertionError(f"{width}px Weltraum {key} differs from manifest")
    if (not page.locator("[data-focused-topic-intro]").is_visible()
            or page.locator("[data-focused-topic-intro]").inner_text() != art["intro"]
            or page.locator("[data-focused-topic-breadcrumb]").inner_text() != "Weltraum"
            or page.locator("[data-filter-topic]").input_value() != "weltraum"):
        raise AssertionError(f"{width}px Weltraum intro/breadcrumb/selector mismatch")
    assert_inside_viewport(
        page, "[data-focused-topic-hero], [data-focused-topic-art], "
        "[data-focused-topic-art] img", width,
    )
    if width <= 720:
        if art_overlaps_title(page):
            raise AssertionError(f"{width}px Weltraum art overlaps mobile heading")
    assert_layout(page, width, "weltraum")


def assert_reviewed_blumen(page, width: int) -> None:
    wait_title(page, "Blumen Ausmalbilder")
    art = BLUMEN_ART
    image = page.locator("[data-focused-topic-art] img")
    page.wait_for_function(
        """() => {
          const img = document.querySelector('[data-focused-topic-art] img');
          return img && img.complete && img.naturalWidth === 1755
            && img.naturalHeight === 896;
        }"""
    )
    hero = page.locator("[data-focused-topic-hero]")
    if (not hero.is_visible() or page.locator("#hero").is_visible()
            or image.count() != 1 or not image.is_visible()):
        raise AssertionError(f"{width}px Blumen art/hero missing")
    if not hero.evaluate(
        "(node) => node.classList.contains('topic-landing-hero--with-art')"
    ):
        raise AssertionError(f"{width}px Blumen missing approved art class")
    for key, expected in (("src", art["image"]), ("alt", art["alt"]),
                          ("width", str(art["width"])),
                          ("height", str(art["height"]))):
        if image.get_attribute(key) != expected:
            raise AssertionError(f"{width}px Blumen {key} differs from manifest")
    if (not page.locator("[data-focused-topic-intro]").is_visible()
            or page.locator("[data-focused-topic-intro]").inner_text() != art["intro"]
            or page.locator("[data-focused-topic-breadcrumb]").inner_text() != "Blumen"
            or page.locator("[data-filter-topic]").input_value() != "blumen"):
        raise AssertionError(f"{width}px Blumen intro/breadcrumb/selector mismatch")
    assert_inside_viewport(
        page, "[data-focused-topic-hero], [data-focused-topic-art], "
        "[data-focused-topic-art] img", width,
    )
    if width <= 720:
        if art_overlaps_title(page):
            raise AssertionError(f"{width}px Blumen art overlaps mobile heading")
    assert_layout(page, width, "blumen")


def assert_reviewed_meerestiere(page, width: int) -> None:
    wait_title(page, "Meerestiere Ausmalbilder")
    art = MEERESTIERE_ART
    image = page.locator("[data-focused-topic-art] img")
    page.wait_for_function(
        """() => {
          const img = document.querySelector('[data-focused-topic-art] img');
          return img && img.complete && img.naturalWidth === 1755
            && img.naturalHeight === 896;
        }"""
    )
    hero = page.locator("[data-focused-topic-hero]")
    if (not hero.is_visible() or page.locator("#hero").is_visible()
            or image.count() != 1 or not image.is_visible()):
        raise AssertionError(f"{width}px Meerestiere art/hero missing")
    if not hero.evaluate(
        "(node) => node.classList.contains('topic-landing-hero--with-art')"
    ):
        raise AssertionError(f"{width}px Meerestiere missing approved art class")
    for key, expected in (("src", art["image"]), ("alt", art["alt"]),
                          ("width", str(art["width"])),
                          ("height", str(art["height"]))):
        if image.get_attribute(key) != expected:
            raise AssertionError(f"{width}px Meerestiere {key} differs from manifest")
    if (not page.locator("[data-focused-topic-intro]").is_visible()
            or page.locator("[data-focused-topic-intro]").inner_text() != art["intro"]
            or page.locator("[data-focused-topic-breadcrumb]").inner_text() != "Meerestiere"
            or page.locator("[data-filter-topic]").input_value() != "meerestiere"):
        raise AssertionError(f"{width}px Meerestiere intro/breadcrumb/selector mismatch")
    assert_inside_viewport(
        page, "[data-focused-topic-hero], [data-focused-topic-art], "
        "[data-focused-topic-art] img", width,
    )
    if width <= 720:
        if art_overlaps_title(page):
            raise AssertionError(f"{width}px Meerestiere art overlaps mobile heading")
    assert_layout(page, width, "meerestiere")


def assert_reviewed_sport(page, width: int) -> None:
    wait_title(page, "Sport Ausmalbilder")
    art = SPORT_ART
    image = page.locator("[data-focused-topic-art] img")
    page.wait_for_function(
        """() => {
          const img = document.querySelector('[data-focused-topic-art] img');
          return img && img.complete && img.naturalWidth === 1755
            && img.naturalHeight === 896;
        }"""
    )
    hero = page.locator("[data-focused-topic-hero]")
    if (not hero.is_visible() or page.locator("#hero").is_visible()
            or image.count() != 1 or not image.is_visible()):
        raise AssertionError(f"{width}px Sport art/hero missing")
    if not hero.evaluate(
        "(node) => node.classList.contains('topic-landing-hero--with-art')"
    ):
        raise AssertionError(f"{width}px Sport missing approved art class")
    for key, expected in (("src", art["image"]), ("alt", art["alt"]),
                          ("width", str(art["width"])),
                          ("height", str(art["height"]))):
        if image.get_attribute(key) != expected:
            raise AssertionError(f"{width}px Sport {key} differs from manifest")
    if (not page.locator("[data-focused-topic-intro]").is_visible()
            or page.locator("[data-focused-topic-intro]").inner_text() != art["intro"]
            or page.locator("[data-focused-topic-breadcrumb]").inner_text() != "Sport"
            or page.locator("[data-filter-topic]").input_value() != "sport"):
        raise AssertionError(f"{width}px Sport intro/breadcrumb/selector mismatch")
    assert_inside_viewport(
        page, "[data-focused-topic-hero], [data-focused-topic-art], "
        "[data-focused-topic-art] img", width,
    )
    if width <= 720:
        if art_overlaps_title(page):
            raise AssertionError(f"{width}px Sport art overlaps mobile heading")
    assert_layout(page, width, "sport")


def assert_reviewed_einhoerner(page, width: int) -> None:
    wait_title(page, "Einhörner Ausmalbilder")
    art = EINHOERNER_ART
    image = page.locator("[data-focused-topic-art] img")
    page.wait_for_function(
        """() => {
          const img = document.querySelector('[data-focused-topic-art] img');
          return img && img.complete && img.naturalWidth === 1755
            && img.naturalHeight === 896;
        }"""
    )
    hero = page.locator("[data-focused-topic-hero]")
    if (not hero.is_visible() or page.locator("#hero").is_visible()
            or image.count() != 1 or not image.is_visible()):
        raise AssertionError(f"{width}px Einhörner art/hero missing")
    if not hero.evaluate(
        "(node) => node.classList.contains('topic-landing-hero--with-art')"
    ):
        raise AssertionError(f"{width}px Einhörner missing approved art class")
    for key, expected in (("src", art["image"]), ("alt", art["alt"]),
                          ("width", str(art["width"])),
                          ("height", str(art["height"]))):
        if image.get_attribute(key) != expected:
            raise AssertionError(f"{width}px Einhörner {key} differs from manifest")
    if (not page.locator("[data-focused-topic-intro]").is_visible()
            or page.locator("[data-focused-topic-intro]").inner_text() != art["intro"]
            or page.locator("[data-focused-topic-breadcrumb]").inner_text() != "Einhörner"
            or page.locator("[data-filter-topic]").input_value() != "einhoerner"):
        raise AssertionError(f"{width}px Einhörner intro/breadcrumb/selector mismatch")
    assert_inside_viewport(
        page, "[data-focused-topic-hero], [data-focused-topic-art], "
        "[data-focused-topic-art] img", width,
    )
    if width <= 720:
        if art_overlaps_title(page):
            raise AssertionError(f"{width}px Einhörner art overlaps mobile heading")
    assert_layout(page, width, "einhoerner")


def assert_reviewed_winter(page, width: int) -> None:
    wait_title(page, "Winter Ausmalbilder")
    art = WINTER_ART
    image = page.locator("[data-focused-topic-art] img")
    page.wait_for_function(
        """() => {
          const img = document.querySelector('[data-focused-topic-art] img');
          return img && img.complete && img.naturalWidth === 1755
            && img.naturalHeight === 896;
        }"""
    )
    hero = page.locator("[data-focused-topic-hero]")
    if (not hero.is_visible() or page.locator("#hero").is_visible()
            or image.count() != 1 or not image.is_visible()):
        raise AssertionError(f"{width}px Winter art/hero missing")
    if not hero.evaluate(
        "(node) => node.classList.contains('topic-landing-hero--with-art')"
    ):
        raise AssertionError(f"{width}px Winter missing approved art class")
    for key, expected in (("src", art["image"]), ("alt", art["alt"]),
                          ("width", str(art["width"])),
                          ("height", str(art["height"]))):
        if image.get_attribute(key) != expected:
            raise AssertionError(f"{width}px Winter {key} differs from manifest")
    if (not page.locator("[data-focused-topic-intro]").is_visible()
            or page.locator("[data-focused-topic-intro]").inner_text() != art["intro"]
            or page.locator("[data-focused-topic-breadcrumb]").inner_text() != "Winter"
            or page.locator("[data-filter-topic]").input_value() != "winter"):
        raise AssertionError(f"{width}px Winter intro/breadcrumb/selector mismatch")
    assert_inside_viewport(
        page, "[data-focused-topic-hero], [data-focused-topic-art], "
        "[data-focused-topic-art] img", width,
    )
    if width <= 720:
        if art_overlaps_title(page):
            raise AssertionError(f"{width}px Winter art overlaps mobile heading")
    assert_layout(page, width, "winter")


def assert_reviewed_advent(page, width: int) -> None:
    wait_title(page, "Advent Ausmalbilder")
    art = ADVENT_ART
    image = page.locator("[data-focused-topic-art] img")
    page.wait_for_function(
        """() => {
          const img = document.querySelector('[data-focused-topic-art] img');
          return img && img.complete && img.naturalWidth === 1755
            && img.naturalHeight === 896;
        }"""
    )
    hero = page.locator("[data-focused-topic-hero]")
    if (not hero.is_visible() or page.locator("#hero").is_visible()
            or image.count() != 1 or not image.is_visible()):
        raise AssertionError(f"{width}px Advent art/hero missing")
    if not hero.evaluate(
        "(node) => node.classList.contains('topic-landing-hero--with-art')"
    ):
        raise AssertionError(f"{width}px Advent missing approved art class")
    for key, expected in (("src", art["image"]), ("alt", art["alt"]),
                          ("width", str(art["width"])),
                          ("height", str(art["height"]))):
        if image.get_attribute(key) != expected:
            raise AssertionError(f"{width}px Advent {key} differs from manifest")
    if (not page.locator("[data-focused-topic-intro]").is_visible()
            or page.locator("[data-focused-topic-intro]").inner_text() != art["intro"]
            or page.locator("[data-focused-topic-breadcrumb]").inner_text() != "Advent"
            or page.locator("[data-filter-topic]").input_value() != "advent"):
        raise AssertionError(f"{width}px Advent intro/breadcrumb/selector mismatch")
    assert_inside_viewport(
        page, "[data-focused-topic-hero], [data-focused-topic-art], "
        "[data-focused-topic-art] img", width,
    )
    if width <= 720:
        if art_overlaps_title(page):
            raise AssertionError(f"{width}px Advent art overlaps mobile heading")
    assert_layout(page, width, "advent")


def assert_reviewed_obst(page, width: int) -> None:
    wait_title(page, "Obst Ausmalbilder")
    art = OBST_ART
    image = page.locator("[data-focused-topic-art] img")
    page.wait_for_function(
        """() => {
          const img = document.querySelector('[data-focused-topic-art] img');
          return img && img.complete && img.naturalWidth === 1755
            && img.naturalHeight === 896;
        }"""
    )
    hero = page.locator("[data-focused-topic-hero]")
    if (not hero.is_visible() or page.locator("#hero").is_visible()
            or image.count() != 1 or not image.is_visible()):
        raise AssertionError(f"{width}px Obst art/hero missing")
    if not hero.evaluate(
        "(node) => node.classList.contains('topic-landing-hero--with-art')"
    ):
        raise AssertionError(f"{width}px Obst missing approved art class")
    for key, expected in (("src", art["image"]), ("alt", art["alt"]),
                          ("width", str(art["width"])),
                          ("height", str(art["height"]))):
        if image.get_attribute(key) != expected:
            raise AssertionError(f"{width}px Obst {key} differs from manifest")
    if (not page.locator("[data-focused-topic-intro]").is_visible()
            or page.locator("[data-focused-topic-intro]").inner_text() != art["intro"]
            or page.locator("[data-focused-topic-breadcrumb]").inner_text() != "Obst"
            or page.locator("[data-filter-topic]").input_value() != "obst"):
        raise AssertionError(f"{width}px Obst intro/breadcrumb/selector mismatch")
    assert_inside_viewport(
        page, "[data-focused-topic-hero], [data-focused-topic-art], "
        "[data-focused-topic-art] img", width,
    )
    if width <= 720:
        if art_overlaps_title(page):
            raise AssertionError(f"{width}px Obst art overlaps mobile heading")
    assert_layout(page, width, "obst")


def assert_reviewed_gemuese(page, width: int) -> None:
    wait_title(page, "Gemüse Ausmalbilder")
    art = GEMUESE_ART
    image = page.locator("[data-focused-topic-art] img")
    page.wait_for_function(
        """() => {
          const img = document.querySelector('[data-focused-topic-art] img');
          return img && img.complete && img.naturalWidth === 1755
            && img.naturalHeight === 896;
        }"""
    )
    hero = page.locator("[data-focused-topic-hero]")
    if (not hero.is_visible() or page.locator("#hero").is_visible()
            or image.count() != 1 or not image.is_visible()):
        raise AssertionError(f"{width}px Gemüse art/hero missing")
    if not hero.evaluate(
        "(node) => node.classList.contains('topic-landing-hero--with-art')"
    ):
        raise AssertionError(f"{width}px Gemüse missing approved art class")
    for key, expected in (("src", art["image"]), ("alt", art["alt"]),
                          ("width", str(art["width"])),
                          ("height", str(art["height"]))):
        if image.get_attribute(key) != expected:
            raise AssertionError(f"{width}px Gemüse {key} differs from manifest")
    if (not page.locator("[data-focused-topic-intro]").is_visible()
            or page.locator("[data-focused-topic-intro]").inner_text() != art["intro"]
            or page.locator("[data-focused-topic-breadcrumb]").inner_text() != "Gemüse"
            or page.locator("[data-filter-topic]").input_value() != "gemuese"):
        raise AssertionError(f"{width}px Gemüse intro/breadcrumb/selector mismatch")
    assert_inside_viewport(
        page, "[data-focused-topic-hero], [data-focused-topic-art], "
        "[data-focused-topic-art] img", width,
    )
    if width <= 720:
        if art_overlaps_title(page):
            raise AssertionError(f"{width}px Gemüse art overlaps mobile heading")
    assert_layout(page, width, "gemuese")


def assert_reviewed_fasching(page, width: int) -> None:
    wait_title(page, "Fasching Ausmalbilder")
    art = FASCHING_ART
    image = page.locator("[data-focused-topic-art] img")
    page.wait_for_function(
        """() => {
          const img = document.querySelector('[data-focused-topic-art] img');
          return img && img.complete && img.naturalWidth === 1755
            && img.naturalHeight === 896;
        }"""
    )
    hero = page.locator("[data-focused-topic-hero]")
    if (not hero.is_visible() or page.locator("#hero").is_visible()
            or image.count() != 1 or not image.is_visible()):
        raise AssertionError(f"{width}px Fasching art/hero missing")
    if not hero.evaluate(
        "(node) => node.classList.contains('topic-landing-hero--with-art')"
    ):
        raise AssertionError(f"{width}px Fasching missing approved art class")
    for key, expected in (("src", art["image"]), ("alt", art["alt"]),
                          ("width", str(art["width"])),
                          ("height", str(art["height"]))):
        if image.get_attribute(key) != expected:
            raise AssertionError(f"{width}px Fasching {key} differs from manifest")
    if (not page.locator("[data-focused-topic-intro]").is_visible()
            or page.locator("[data-focused-topic-intro]").inner_text() != art["intro"]
            or page.locator("[data-focused-topic-breadcrumb]").inner_text() != "Fasching"
            or page.locator("[data-filter-topic]").input_value() != "fasching"):
        raise AssertionError(f"{width}px Fasching intro/breadcrumb/selector mismatch")
    assert_inside_viewport(
        page, "[data-focused-topic-hero], [data-focused-topic-art], "
        "[data-focused-topic-art] img", width,
    )
    if width <= 720:
        # Compare both rectangles in one DOM read: Back may restore scroll
        # between separate bounding_box() calls. Keep the same 1px tolerance.
        bounds = page.evaluate("""() => {
          const title = document.querySelector('[data-focused-topic-title]');
          const image = document.querySelector('[data-focused-topic-art] img');
          if (!title || !image) return null;
          const t = title.getBoundingClientRect();
          const a = image.getBoundingClientRect();
          return {titleBottom: t.bottom, artTop: a.top};
        }""")
        if bounds is None or bounds["artTop"] < bounds["titleBottom"] - 1:
            raise AssertionError(f"{width}px Fasching art overlaps mobile heading: {bounds}")
    assert_layout(page, width, "fasching")


def assert_reviewed_fruehling(page, width: int) -> None:
    wait_title(page, "Frühling Ausmalbilder")
    art = FRUEHLING_ART
    image = page.locator("[data-focused-topic-art] img")
    page.wait_for_function(
        """() => {
          const img = document.querySelector('[data-focused-topic-art] img');
          return img && img.complete && img.naturalWidth === 1755
            && img.naturalHeight === 896;
        }"""
    )
    hero = page.locator("[data-focused-topic-hero]")
    if (not hero.is_visible() or page.locator("#hero").is_visible()
            or image.count() != 1 or not image.is_visible()):
        raise AssertionError(f"{width}px Frühling art/hero missing")
    if not hero.evaluate(
        "(node) => node.classList.contains('topic-landing-hero--with-art')"
    ):
        raise AssertionError(f"{width}px Frühling missing approved art class")
    for key, expected in (("src", art["image"]), ("alt", art["alt"]),
                          ("width", str(art["width"])),
                          ("height", str(art["height"]))):
        if image.get_attribute(key) != expected:
            raise AssertionError(f"{width}px Frühling {key} differs from manifest")
    if (not page.locator("[data-focused-topic-intro]").is_visible()
            or page.locator("[data-focused-topic-intro]").inner_text() != art["intro"]
            or page.locator("[data-focused-topic-breadcrumb]").inner_text() != "Frühling"
            or page.locator("[data-filter-topic]").input_value() != "fruehling"):
        raise AssertionError(f"{width}px Frühling intro/breadcrumb/selector mismatch")
    assert_inside_viewport(
        page, "[data-focused-topic-hero], [data-focused-topic-art], "
        "[data-focused-topic-art] img", width,
    )
    if width <= 720:
        # Compare both rectangles in one DOM read: Back may restore scroll
        # between separate bounding_box() calls. Keep the same 1px tolerance.
        bounds = page.evaluate("""() => {
          const title = document.querySelector('[data-focused-topic-title]');
          const image = document.querySelector('[data-focused-topic-art] img');
          if (!title || !image) return null;
          const t = title.getBoundingClientRect();
          const a = image.getBoundingClientRect();
          return {titleBottom: t.bottom, artTop: a.top};
        }""")
        if bounds is None or bounds["artTop"] < bounds["titleBottom"] - 1:
            raise AssertionError(f"{width}px Frühling art overlaps mobile heading: {bounds}")
    assert_layout(page, width, "fruehling")


def assert_reviewed_ostern(page, width: int) -> None:
    wait_title(page, "Ostern Ausmalbilder")
    art = OSTERN_ART
    image = page.locator("[data-focused-topic-art] img")
    page.wait_for_function(
        """() => {
          const img = document.querySelector('[data-focused-topic-art] img');
          return img && img.complete && img.naturalWidth === 1755
            && img.naturalHeight === 896;
        }"""
    )
    hero = page.locator("[data-focused-topic-hero]")
    if (not hero.is_visible() or page.locator("#hero").is_visible()
            or image.count() != 1 or not image.is_visible()):
        raise AssertionError(f"{width}px Ostern art/hero missing")
    if not hero.evaluate(
        "(node) => node.classList.contains('topic-landing-hero--with-art')"
    ):
        raise AssertionError(f"{width}px Ostern missing approved art class")
    for key, expected in (("src", art["image"]), ("alt", art["alt"]),
                          ("width", str(art["width"])),
                          ("height", str(art["height"]))):
        if image.get_attribute(key) != expected:
            raise AssertionError(f"{width}px Ostern {key} differs from manifest")
    if (not page.locator("[data-focused-topic-intro]").is_visible()
            or page.locator("[data-focused-topic-intro]").inner_text() != art["intro"]
            or page.locator("[data-focused-topic-breadcrumb]").inner_text() != "Ostern"
            or page.locator("[data-filter-topic]").input_value() != "ostern"):
        raise AssertionError(f"{width}px Ostern intro/breadcrumb/selector mismatch")
    assert_inside_viewport(
        page, "[data-focused-topic-hero], [data-focused-topic-art], "
        "[data-focused-topic-art] img", width,
    )
    if width <= 720:
        # Compare both rectangles in one DOM read: Back may restore scroll
        # between separate bounding_box() calls. Keep the same 1px tolerance.
        bounds = page.evaluate("""() => {
          const title = document.querySelector('[data-focused-topic-title]');
          const image = document.querySelector('[data-focused-topic-art] img');
          if (!title || !image) return null;
          const t = title.getBoundingClientRect();
          const a = image.getBoundingClientRect();
          return {titleBottom: t.bottom, artTop: a.top};
        }""")
        if bounds is None or bounds["artTop"] < bounds["titleBottom"] - 1:
            raise AssertionError(f"{width}px Ostern art overlaps mobile heading: {bounds}")
    assert_layout(page, width, "ostern")


def assert_reviewed_muttertag(page, width: int) -> None:
    wait_title(page, "Muttertag Ausmalbilder")
    art = MUTTERTAG_ART
    image = page.locator("[data-focused-topic-art] img")
    page.wait_for_function(
        """() => {
          const img = document.querySelector('[data-focused-topic-art] img');
          return img && img.complete && img.naturalWidth === 1755
            && img.naturalHeight === 896;
        }"""
    )
    hero = page.locator("[data-focused-topic-hero]")
    if (not hero.is_visible() or page.locator("#hero").is_visible()
            or image.count() != 1 or not image.is_visible()):
        raise AssertionError(f"{width}px Muttertag art/hero missing")
    if not hero.evaluate(
        "(node) => node.classList.contains('topic-landing-hero--with-art')"
    ):
        raise AssertionError(f"{width}px Muttertag missing approved art class")
    for key, expected in (("src", art["image"]), ("alt", art["alt"]),
                          ("width", str(art["width"])),
                          ("height", str(art["height"]))):
        if image.get_attribute(key) != expected:
            raise AssertionError(f"{width}px Muttertag {key} differs from manifest")
    if (not page.locator("[data-focused-topic-intro]").is_visible()
            or page.locator("[data-focused-topic-intro]").inner_text() != art["intro"]
            or page.locator("[data-focused-topic-breadcrumb]").inner_text() != "Muttertag"
            or page.locator("[data-filter-topic]").input_value() != "muttertag"):
        raise AssertionError(f"{width}px Muttertag intro/breadcrumb/selector mismatch")
    assert_inside_viewport(
        page, "[data-focused-topic-hero], [data-focused-topic-art], "
        "[data-focused-topic-art] img", width,
    )
    if width <= 720:
        # Compare both rectangles in one DOM read: Back may restore scroll
        # between separate bounding_box() calls. Keep the same 1px tolerance.
        bounds = page.evaluate("""() => {
          const title = document.querySelector('[data-focused-topic-title]');
          const image = document.querySelector('[data-focused-topic-art] img');
          if (!title || !image) return null;
          const t = title.getBoundingClientRect();
          const a = image.getBoundingClientRect();
          return {titleBottom: t.bottom, artTop: a.top};
        }""")
        if bounds is None or bounds["artTop"] < bounds["titleBottom"] - 1:
            raise AssertionError(f"{width}px Muttertag art overlaps mobile heading: {bounds}")
    assert_layout(page, width, "muttertag")


def assert_reviewed_sommer(page, width: int) -> None:
    wait_title(page, "Sommer Ausmalbilder")
    art = SOMMER_ART
    image = page.locator("[data-focused-topic-art] img")
    page.wait_for_function(
        """() => {
          const img = document.querySelector('[data-focused-topic-art] img');
          return img && img.complete && img.naturalWidth === 1755
            && img.naturalHeight === 896;
        }"""
    )
    hero = page.locator("[data-focused-topic-hero]")
    if (not hero.is_visible() or page.locator("#hero").is_visible()
            or image.count() != 1 or not image.is_visible()):
        raise AssertionError(f"{width}px Sommer art/hero missing")
    if not hero.evaluate(
        "(node) => node.classList.contains('topic-landing-hero--with-art')"
    ):
        raise AssertionError(f"{width}px Sommer missing approved art class")
    for key, expected in (("src", art["image"]), ("alt", art["alt"]),
                          ("width", str(art["width"])),
                          ("height", str(art["height"]))):
        if image.get_attribute(key) != expected:
            raise AssertionError(f"{width}px Sommer {key} differs from manifest")
    if (not page.locator("[data-focused-topic-intro]").is_visible()
            or page.locator("[data-focused-topic-intro]").inner_text() != art["intro"]
            or page.locator("[data-focused-topic-breadcrumb]").inner_text() != "Sommer"
            or page.locator("[data-filter-topic]").input_value() != "sommer"):
        raise AssertionError(f"{width}px Sommer intro/breadcrumb/selector mismatch")
    assert_inside_viewport(
        page, "[data-focused-topic-hero], [data-focused-topic-art], "
        "[data-focused-topic-art] img", width,
    )
    if width <= 720:
        # Compare both rectangles in one DOM read: Back may restore scroll
        # between separate bounding_box() calls. Keep the same 1px tolerance.
        bounds = page.evaluate("""() => {
          const title = document.querySelector('[data-focused-topic-title]');
          const image = document.querySelector('[data-focused-topic-art] img');
          if (!title || !image) return null;
          const t = title.getBoundingClientRect();
          const a = image.getBoundingClientRect();
          return {titleBottom: t.bottom, artTop: a.top};
        }""")
        if bounds is None or bounds["artTop"] < bounds["titleBottom"] - 1:
            raise AssertionError(f"{width}px Sommer art overlaps mobile heading: {bounds}")
    assert_layout(page, width, "sommer")


def assert_reviewed_halloween(page, width: int) -> None:
    wait_title(page, "Halloween Ausmalbilder")
    art = HALLOWEEN_ART
    image = page.locator("[data-focused-topic-art] img")
    page.wait_for_function(
        """() => {
          const img = document.querySelector('[data-focused-topic-art] img');
          return img && img.complete && img.naturalWidth === 1755
            && img.naturalHeight === 896;
        }"""
    )
    hero = page.locator("[data-focused-topic-hero]")
    if (not hero.is_visible() or page.locator("#hero").is_visible()
            or image.count() != 1 or not image.is_visible()):
        raise AssertionError(f"{width}px Halloween art/hero missing")
    if not hero.evaluate(
        "(node) => node.classList.contains('topic-landing-hero--with-art')"
    ):
        raise AssertionError(f"{width}px Halloween missing approved art class")
    for key, expected in (("src", art["image"]), ("alt", art["alt"]),
                          ("width", str(art["width"])),
                          ("height", str(art["height"]))):
        if image.get_attribute(key) != expected:
            raise AssertionError(f"{width}px Halloween {key} differs from manifest")
    if (not page.locator("[data-focused-topic-intro]").is_visible()
            or page.locator("[data-focused-topic-intro]").inner_text() != art["intro"]
            or page.locator("[data-focused-topic-breadcrumb]").inner_text() != "Halloween"
            or page.locator("[data-filter-topic]").input_value() != "halloween"):
        raise AssertionError(f"{width}px Halloween intro/breadcrumb/selector mismatch")
    assert_inside_viewport(
        page, "[data-focused-topic-hero], [data-focused-topic-art], "
        "[data-focused-topic-art] img", width,
    )
    if width <= 720:
        # Compare both rectangles in one DOM read: Back may restore scroll
        # between separate bounding_box() calls. Keep the same 1px tolerance.
        bounds = page.evaluate("""() => {
          const title = document.querySelector('[data-focused-topic-title]');
          const image = document.querySelector('[data-focused-topic-art] img');
          if (!title || !image) return null;
          const t = title.getBoundingClientRect();
          const a = image.getBoundingClientRect();
          return {titleBottom: t.bottom, artTop: a.top};
        }""")
        if bounds is None or bounds["artTop"] < bounds["titleBottom"] - 1:
            raise AssertionError(f"{width}px Halloween art overlaps mobile heading: {bounds}")
    assert_layout(page, width, "halloween")


def assert_label_only(page, width: int, slug: str, label: str) -> None:
    wait_title(page, label + " Ausmalbilder")
    if not page.locator("[data-focused-topic-hero]").is_visible():
        raise AssertionError(f"{width}px {slug}: managed label-only Hero hidden")
    if page.locator("#hero").is_visible():
        raise AssertionError(f"{width}px {slug}: duplicate home Hero")
    if page.locator("[data-focused-topic-breadcrumb]").inner_text() != label:
        raise AssertionError(f"{width}px {slug}: label breadcrumb mismatch")
    if page.locator("[data-focused-topic-intro]").is_visible():
        raise AssertionError(f"{width}px {slug}: invented editorial text")
    if page.locator("[data-focused-topic-art]").is_visible():
        raise AssertionError(f"{width}px {slug}: unrelated art container visible")
    if page.locator("[data-focused-topic-art] img").count():
        raise AssertionError(f"{width}px {slug}: stale approved image")
    if page.locator("[data-focused-topic-hero]").evaluate(
        "(node) => node.classList.contains('topic-landing-hero--with-art')"
    ):
        raise AssertionError(f"{width}px {slug}: stale art CSS modifier")
    if page.locator("[data-filter-topic]").input_value() != slug:
        raise AssertionError(f"{width}px {slug}: Topic selector not updated")
    if page.locator("[data-gallery-topic-actions]").is_hidden():
        raise AssertionError(f"{width}px {slug}: managed gallery controls missing")
    if page.locator(".header-search").get_attribute("href") != "/#hero":
        raise AssertionError(f"{width}px {slug}: header search link incorrect")
    assert_layout(page, width, slug)


def case(browser, origin: str, width: int) -> None:
    page = browser.new_page(viewport={"width": width, "height": 1000})
    try:
        for suffix, payload in (
            ("catalog.json", CATALOG),
            ("categories.json", CATEGORIES_FIXTURE),
            ("topics.json", TOPICS),
        ):
            page.route("**/" + suffix, lambda route, _request, data=payload: route.fulfill(
                status=200, content_type="application/json",
                body=json.dumps(data, ensure_ascii=False),
            ))
        page.goto(
            origin + "/index.html?topic=herbst&campaign=hero-qa",
            wait_until="domcontentloaded",
        )
        assert_reviewed_herbst(page, width)

        chooser = page.locator("[data-filter-topic]")
        # Selecting a topic with an approved landing page (Herbst and all
        # #709 topics) navigates to its separate canonical route; every such
        # topic has its own case below. Only label-only topics remain in the
        # same-document picker/history flow tested here.
        choose_topic(page, "einsatzfahrzeuge")
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        if "topic=einsatzfahrzeuge" not in page.url or "campaign=hero-qa" not in page.url:
            raise AssertionError(f"{width}px Topic/campaign URL lost")
        choose_topic(page, "maerchen-abenteuer")
        assert_label_only(page, width, "maerchen-abenteuer", "Märchen & Abenteuer")

        # Back/Forward are real popstate transitions, not synthetic DOM mocks.
        page.go_back()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_herbst(page, width)
        page.go_forward()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")

        choose_topic(page, "")
        page.wait_for_function(
            "() => !document.querySelector('[data-focused-topic-hero]')?.hidden"
            " === false && !document.querySelector('#hero')?.hidden"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px unfiltered home retained Topic art")

        page.goto(origin + "/index.html?topic=not-managed", wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if page.locator("[data-focused-topic-hero]").is_visible():
            raise AssertionError(f"{width}px unknown Topic fabricated Hero")
        if page.locator("[data-focused-topic-art] img").count():
            raise AssertionError(f"{width}px unknown Topic inherited approved artwork")
        if page.locator("[data-filter-topic]").input_value():
            raise AssertionError(f"{width}px unknown Topic accepted by chooser")
        if not page.locator("#hero").is_visible():
            raise AssertionError(f"{width}px unknown Topic did not fall back home")
        print(f"Topic Hero Chromium {width}px: approved/fallback/history/unknown PASS")
    finally:
        page.close()




def sport_case(browser, origin: str, width: int) -> None:
    """#613: verified Sport art, browsing and Back/Forward transitions."""
    page = browser.new_page(viewport={"width": width, "height": 1000})
    try:
        for suffix, payload in (
            ("catalog.json", CATALOG),
            ("categories.json", CATEGORIES_FIXTURE),
            ("topics.json", TOPICS),
        ):
            page.route("**/" + suffix, lambda route, _request, data=payload: route.fulfill(
                status=200, content_type="application/json",
                body=json.dumps(data, ensure_ascii=False),
            ))
        page.goto(origin + "/index.html?topic=sport&campaign=hero-qa",
                  wait_until="domcontentloaded")
        assert_reviewed_sport(page, width)
        chooser = page.locator("[data-filter-topic]")
        choose_topic(page, "einsatzfahrzeuge")
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_sport(page, width)
        page.go_forward()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        choose_topic(page, "fasching")
        assert_reviewed_fasching(page, width)
        page.go_back()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_sport(page, width)
        choose_topic(page, "")
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px Sport art leaked into unfiltered home")
        page.goto(origin + "/index.html?topic=unknown-sport",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px invalid Sport topic fabricated a Hero")
        print(f"Sport Topic Hero {width}px: approved/history/fallback PASS")
    finally:
        page.close()

def einhoerner_case(browser, origin: str, width: int) -> None:
    """#615: verified Einhörner art, browsing and Back/Forward transitions."""
    page = browser.new_page(viewport={"width": width, "height": 1000})
    try:
        for suffix, payload in (
            ("catalog.json", CATALOG),
            ("categories.json", CATEGORIES_FIXTURE),
            ("topics.json", TOPICS),
        ):
            page.route("**/" + suffix, lambda route, _request, data=payload: route.fulfill(
                status=200, content_type="application/json",
                body=json.dumps(data, ensure_ascii=False),
            ))
        page.goto(origin + "/index.html?topic=einhoerner&campaign=hero-qa",
                  wait_until="domcontentloaded")
        assert_reviewed_einhoerner(page, width)
        chooser = page.locator("[data-filter-topic]")
        label = page.locator('label[for="filter-topic"]')
        if (not label.is_visible() or label.inner_text().strip() != "Thema"
                or chooser.evaluate("el => el.tagName") != "SELECT"):
            raise AssertionError(f"{width}px Einhörner native Thema selector missing")
        control = topic_control(page)
        control.focus()
        if not control.evaluate("el => document.activeElement === el"):
            raise AssertionError(f"{width}px Einhörner keyboard focus missing")
        choose_topic(page, "einsatzfahrzeuge")
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_einhoerner(page, width)
        page.go_forward()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        choose_topic(page, "fasching")
        assert_reviewed_fasching(page, width)
        page.go_back()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_einhoerner(page, width)
        choose_topic(page, "")
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px Einhörner art leaked into unfiltered home")
        page.goto(origin + "/index.html?topic=unknown-einhoerner",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px invalid Einhörner topic fabricated a Hero")
        # Source-approved art cannot register a Topic absent from runtime.
        page.unroute("**/topics.json")
        no_unicorns = dict(TOPICS)
        no_unicorns["topics"] = [
            item for item in TOPICS["topics"] if item["id"] != "einhoerner"
        ]
        page.route("**/topics.json", lambda route, _request: route.fulfill(
            status=200, content_type="application/json",
            body=json.dumps(no_unicorns, ensure_ascii=False),
        ))
        page.goto(origin + "/index.html?topic=einhoerner",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()
                or page.locator("[data-filter-topic]").input_value()):
            raise AssertionError(f"{width}px unregistered Einhörner Topic created art")
        print(f"Einhörner Topic Hero {width}px: approved/history/fallback PASS")
    finally:
        page.close()

def weihnachten_case(browser, origin: str, width: int) -> None:
    """#709: verified Weihnachten art, browsing and Back/Forward transitions."""
    page = browser.new_page(viewport={"width": width, "height": 1000})
    try:
        for suffix, payload in (
            ("catalog.json", CATALOG),
            ("categories.json", CATEGORIES_FIXTURE),
            ("topics.json", TOPICS),
        ):
            page.route("**/" + suffix, lambda route, _request, data=payload: route.fulfill(
                status=200, content_type="application/json",
                body=json.dumps(data, ensure_ascii=False),
            ))
        page.goto(origin + "/index.html?topic=weihnachten&campaign=hero-qa",
                  wait_until="domcontentloaded")
        assert_reviewed_weihnachten(page, width)
        chooser = page.locator("[data-filter-topic]")
        label = page.locator('label[for="filter-topic"]')
        if (not label.is_visible() or label.inner_text().strip() != "Thema"
                or chooser.evaluate("el => el.tagName") != "SELECT"):
            raise AssertionError(f"{width}px Weihnachten native Thema selector missing")
        control = topic_control(page)
        control.focus()
        if not control.evaluate("el => document.activeElement === el"):
            raise AssertionError(f"{width}px Weihnachten keyboard focus missing")
        choose_topic(page, "einsatzfahrzeuge")
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_weihnachten(page, width)
        page.go_forward()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        choose_topic(page, "fasching")
        assert_reviewed_fasching(page, width)
        page.go_back()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_weihnachten(page, width)
        choose_topic(page, "")
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px Weihnachten art leaked into unfiltered home")
        page.goto(origin + "/index.html?topic=unknown-weihnachten",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px invalid Weihnachten topic fabricated a Hero")
        # Source-approved art cannot register a Topic absent from runtime.
        page.unroute("**/topics.json")
        no_weihnachten = dict(TOPICS)
        no_weihnachten["topics"] = [
            item for item in TOPICS["topics"] if item["id"] != "weihnachten"
        ]
        page.route("**/topics.json", lambda route, _request: route.fulfill(
            status=200, content_type="application/json",
            body=json.dumps(no_weihnachten, ensure_ascii=False),
        ))
        page.goto(origin + "/index.html?topic=weihnachten",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()
                or page.locator("[data-filter-topic]").input_value()):
            raise AssertionError(f"{width}px unregistered Weihnachten Topic created art")
        print(f"Weihnachten Topic Hero {width}px: approved/history/fallback PASS")
    finally:
        page.close()


def blumen_case(browser, origin: str, width: int) -> None:
    """#709: verified Blumen art, browsing and Back/Forward transitions."""
    page = browser.new_page(viewport={"width": width, "height": 1000})
    try:
        for suffix, payload in (
            ("catalog.json", CATALOG),
            ("categories.json", CATEGORIES_FIXTURE),
            ("topics.json", TOPICS),
        ):
            page.route("**/" + suffix, lambda route, _request, data=payload: route.fulfill(
                status=200, content_type="application/json",
                body=json.dumps(data, ensure_ascii=False),
            ))
        page.goto(origin + "/index.html?topic=blumen&campaign=hero-qa",
                  wait_until="domcontentloaded")
        assert_reviewed_blumen(page, width)
        chooser = page.locator("[data-filter-topic]")
        label = page.locator('label[for="filter-topic"]')
        if (not label.is_visible() or label.inner_text().strip() != "Thema"
                or chooser.evaluate("el => el.tagName") != "SELECT"):
            raise AssertionError(f"{width}px Blumen native Thema selector missing")
        control = topic_control(page)
        control.focus()
        if not control.evaluate("el => document.activeElement === el"):
            raise AssertionError(f"{width}px Blumen keyboard focus missing")
        choose_topic(page, "einsatzfahrzeuge")
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_blumen(page, width)
        page.go_forward()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        choose_topic(page, "fasching")
        assert_reviewed_fasching(page, width)
        page.go_back()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_blumen(page, width)
        choose_topic(page, "")
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px Blumen art leaked into unfiltered home")
        page.goto(origin + "/index.html?topic=unknown-blumen",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px invalid Blumen topic fabricated a Hero")
        # Source-approved art cannot register a Topic absent from runtime.
        page.unroute("**/topics.json")
        no_blumen = dict(TOPICS)
        no_blumen["topics"] = [
            item for item in TOPICS["topics"] if item["id"] != "blumen"
        ]
        page.route("**/topics.json", lambda route, _request: route.fulfill(
            status=200, content_type="application/json",
            body=json.dumps(no_blumen, ensure_ascii=False),
        ))
        page.goto(origin + "/index.html?topic=blumen",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()
                or page.locator("[data-filter-topic]").input_value()):
            raise AssertionError(f"{width}px unregistered Blumen Topic created art")
        print(f"Blumen Topic Hero {width}px: approved/history/fallback PASS")
    finally:
        page.close()


def dinosaurier_case(browser, origin: str, width: int) -> None:
    """#709: verified Dinosaurier art, browsing and Back/Forward transitions."""
    page = browser.new_page(viewport={"width": width, "height": 1000})
    try:
        for suffix, payload in (
            ("catalog.json", CATALOG),
            ("categories.json", CATEGORIES_FIXTURE),
            ("topics.json", TOPICS),
        ):
            page.route("**/" + suffix, lambda route, _request, data=payload: route.fulfill(
                status=200, content_type="application/json",
                body=json.dumps(data, ensure_ascii=False),
            ))
        page.goto(origin + "/index.html?topic=dinosaurier&campaign=hero-qa",
                  wait_until="domcontentloaded")
        assert_reviewed_dinosaurier(page, width)
        chooser = page.locator("[data-filter-topic]")
        label = page.locator('label[for="filter-topic"]')
        if (not label.is_visible() or label.inner_text().strip() != "Thema"
                or chooser.evaluate("el => el.tagName") != "SELECT"):
            raise AssertionError(f"{width}px Dinosaurier native Thema selector missing")
        control = topic_control(page)
        control.focus()
        if not control.evaluate("el => document.activeElement === el"):
            raise AssertionError(f"{width}px Dinosaurier keyboard focus missing")
        choose_topic(page, "einsatzfahrzeuge")
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_dinosaurier(page, width)
        page.go_forward()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        choose_topic(page, "fasching")
        assert_reviewed_fasching(page, width)
        page.go_back()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_dinosaurier(page, width)
        choose_topic(page, "")
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px Dinosaurier art leaked into unfiltered home")
        page.goto(origin + "/index.html?topic=unknown-dinosaurier",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px invalid Dinosaurier topic fabricated a Hero")
        # Source-approved art cannot register a Topic absent from runtime.
        page.unroute("**/topics.json")
        no_dinosaurier = dict(TOPICS)
        no_dinosaurier["topics"] = [
            item for item in TOPICS["topics"] if item["id"] != "dinosaurier"
        ]
        page.route("**/topics.json", lambda route, _request: route.fulfill(
            status=200, content_type="application/json",
            body=json.dumps(no_dinosaurier, ensure_ascii=False),
        ))
        page.goto(origin + "/index.html?topic=dinosaurier",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()
                or page.locator("[data-filter-topic]").input_value()):
            raise AssertionError(f"{width}px unregistered Dinosaurier Topic created art")
        print(f"Dinosaurier Topic Hero {width}px: approved/history/fallback PASS")
    finally:
        page.close()


def bauernhof_case(browser, origin: str, width: int) -> None:
    """#709: verified Bauernhof art, browsing and Back/Forward transitions."""
    page = browser.new_page(viewport={"width": width, "height": 1000})
    try:
        for suffix, payload in (
            ("catalog.json", CATALOG),
            ("categories.json", CATEGORIES_FIXTURE),
            ("topics.json", TOPICS),
        ):
            page.route("**/" + suffix, lambda route, _request, data=payload: route.fulfill(
                status=200, content_type="application/json",
                body=json.dumps(data, ensure_ascii=False),
            ))
        page.goto(origin + "/index.html?topic=bauernhof&campaign=hero-qa",
                  wait_until="domcontentloaded")
        assert_reviewed_bauernhof(page, width)
        chooser = page.locator("[data-filter-topic]")
        label = page.locator('label[for="filter-topic"]')
        if (not label.is_visible() or label.inner_text().strip() != "Thema"
                or chooser.evaluate("el => el.tagName") != "SELECT"):
            raise AssertionError(f"{width}px Bauernhof native Thema selector missing")
        control = topic_control(page)
        control.focus()
        if not control.evaluate("el => document.activeElement === el"):
            raise AssertionError(f"{width}px Bauernhof keyboard focus missing")
        choose_topic(page, "einsatzfahrzeuge")
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_bauernhof(page, width)
        page.go_forward()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        choose_topic(page, "fasching")
        assert_reviewed_fasching(page, width)
        page.go_back()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_bauernhof(page, width)
        choose_topic(page, "")
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px Bauernhof art leaked into unfiltered home")
        page.goto(origin + "/index.html?topic=unknown-bauernhof",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px invalid Bauernhof topic fabricated a Hero")
        # Source-approved art cannot register a Topic absent from runtime.
        page.unroute("**/topics.json")
        no_bauernhof = dict(TOPICS)
        no_bauernhof["topics"] = [
            item for item in TOPICS["topics"] if item["id"] != "bauernhof"
        ]
        page.route("**/topics.json", lambda route, _request: route.fulfill(
            status=200, content_type="application/json",
            body=json.dumps(no_bauernhof, ensure_ascii=False),
        ))
        page.goto(origin + "/index.html?topic=bauernhof",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()
                or page.locator("[data-filter-topic]").input_value()):
            raise AssertionError(f"{width}px unregistered Bauernhof Topic created art")
        print(f"Bauernhof Topic Hero {width}px: approved/history/fallback PASS")
    finally:
        page.close()


def weltraum_case(browser, origin: str, width: int) -> None:
    """#709: verified Weltraum art, browsing and Back/Forward transitions."""
    page = browser.new_page(viewport={"width": width, "height": 1000})
    try:
        for suffix, payload in (
            ("catalog.json", CATALOG),
            ("categories.json", CATEGORIES_FIXTURE),
            ("topics.json", TOPICS),
        ):
            page.route("**/" + suffix, lambda route, _request, data=payload: route.fulfill(
                status=200, content_type="application/json",
                body=json.dumps(data, ensure_ascii=False),
            ))
        page.goto(origin + "/index.html?topic=weltraum&campaign=hero-qa",
                  wait_until="domcontentloaded")
        assert_reviewed_weltraum(page, width)
        chooser = page.locator("[data-filter-topic]")
        label = page.locator('label[for="filter-topic"]')
        if (not label.is_visible() or label.inner_text().strip() != "Thema"
                or chooser.evaluate("el => el.tagName") != "SELECT"):
            raise AssertionError(f"{width}px Weltraum native Thema selector missing")
        control = topic_control(page)
        control.focus()
        if not control.evaluate("el => document.activeElement === el"):
            raise AssertionError(f"{width}px Weltraum keyboard focus missing")
        choose_topic(page, "einsatzfahrzeuge")
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_weltraum(page, width)
        page.go_forward()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        choose_topic(page, "fasching")
        assert_reviewed_fasching(page, width)
        page.go_back()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_weltraum(page, width)
        choose_topic(page, "")
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px Weltraum art leaked into unfiltered home")
        page.goto(origin + "/index.html?topic=unknown-weltraum",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px invalid Weltraum topic fabricated a Hero")
        # Source-approved art cannot register a Topic absent from runtime.
        page.unroute("**/topics.json")
        no_weltraum = dict(TOPICS)
        no_weltraum["topics"] = [
            item for item in TOPICS["topics"] if item["id"] != "weltraum"
        ]
        page.route("**/topics.json", lambda route, _request: route.fulfill(
            status=200, content_type="application/json",
            body=json.dumps(no_weltraum, ensure_ascii=False),
        ))
        page.goto(origin + "/index.html?topic=weltraum",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()
                or page.locator("[data-filter-topic]").input_value()):
            raise AssertionError(f"{width}px unregistered Weltraum Topic created art")
        print(f"Weltraum Topic Hero {width}px: approved/history/fallback PASS")
    finally:
        page.close()


def meerestiere_case(browser, origin: str, width: int) -> None:
    """#709: verified Meerestiere art, browsing and Back/Forward transitions."""
    page = browser.new_page(viewport={"width": width, "height": 1000})
    try:
        for suffix, payload in (
            ("catalog.json", CATALOG),
            ("categories.json", CATEGORIES_FIXTURE),
            ("topics.json", TOPICS),
        ):
            page.route("**/" + suffix, lambda route, _request, data=payload: route.fulfill(
                status=200, content_type="application/json",
                body=json.dumps(data, ensure_ascii=False),
            ))
        page.goto(origin + "/index.html?topic=meerestiere&campaign=hero-qa",
                  wait_until="domcontentloaded")
        assert_reviewed_meerestiere(page, width)
        chooser = page.locator("[data-filter-topic]")
        label = page.locator('label[for="filter-topic"]')
        if (not label.is_visible() or label.inner_text().strip() != "Thema"
                or chooser.evaluate("el => el.tagName") != "SELECT"):
            raise AssertionError(f"{width}px Meerestiere native Thema selector missing")
        control = topic_control(page)
        control.focus()
        if not control.evaluate("el => document.activeElement === el"):
            raise AssertionError(f"{width}px Meerestiere keyboard focus missing")
        choose_topic(page, "einsatzfahrzeuge")
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_meerestiere(page, width)
        page.go_forward()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        choose_topic(page, "fasching")
        assert_reviewed_fasching(page, width)
        page.go_back()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_meerestiere(page, width)
        choose_topic(page, "")
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px Meerestiere art leaked into unfiltered home")
        page.goto(origin + "/index.html?topic=unknown-meerestiere",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px invalid Meerestiere topic fabricated a Hero")
        # Source-approved art cannot register a Topic absent from runtime.
        page.unroute("**/topics.json")
        no_meerestiere = dict(TOPICS)
        no_meerestiere["topics"] = [
            item for item in TOPICS["topics"] if item["id"] != "meerestiere"
        ]
        page.route("**/topics.json", lambda route, _request: route.fulfill(
            status=200, content_type="application/json",
            body=json.dumps(no_meerestiere, ensure_ascii=False),
        ))
        page.goto(origin + "/index.html?topic=meerestiere",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()
                or page.locator("[data-filter-topic]").input_value()):
            raise AssertionError(f"{width}px unregistered Meerestiere Topic created art")
        print(f"Meerestiere Topic Hero {width}px: approved/history/fallback PASS")
    finally:
        page.close()


def winter_case(browser, origin: str, width: int) -> None:
    """#617: verified Winter art, browsing and Back/Forward transitions."""
    page = browser.new_page(viewport={"width": width, "height": 1000})
    try:
        for suffix, payload in (
            ("catalog.json", CATALOG),
            ("categories.json", CATEGORIES_FIXTURE),
            ("topics.json", TOPICS),
        ):
            page.route("**/" + suffix, lambda route, _request, data=payload: route.fulfill(
                status=200, content_type="application/json",
                body=json.dumps(data, ensure_ascii=False),
            ))
        page.goto(origin + "/index.html?topic=winter&campaign=hero-qa",
                  wait_until="domcontentloaded")
        assert_reviewed_winter(page, width)
        chooser = page.locator("[data-filter-topic]")
        label = page.locator('label[for="filter-topic"]')
        if (not label.is_visible() or label.inner_text().strip() != "Thema"
                or chooser.evaluate("el => el.tagName") != "SELECT"):
            raise AssertionError(f"{width}px Winter native Thema selector missing")
        control = topic_control(page)
        control.focus()
        if not control.evaluate("el => document.activeElement === el"):
            raise AssertionError(f"{width}px Winter keyboard focus missing")
        choose_topic(page, "einsatzfahrzeuge")
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_winter(page, width)
        page.go_forward()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        choose_topic(page, "fasching")
        assert_reviewed_fasching(page, width)
        page.go_back()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_winter(page, width)
        choose_topic(page, "")
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px Winter art leaked into unfiltered home")
        page.goto(origin + "/index.html?topic=unknown-winter",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px invalid Winter topic fabricated a Hero")
        # Source-approved art cannot register a Topic absent from runtime.
        page.unroute("**/topics.json")
        no_winter = dict(TOPICS)
        no_winter["topics"] = [
            item for item in TOPICS["topics"] if item["id"] != "winter"
        ]
        page.route("**/topics.json", lambda route, _request: route.fulfill(
            status=200, content_type="application/json",
            body=json.dumps(no_winter, ensure_ascii=False),
        ))
        page.goto(origin + "/index.html?topic=winter",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()
                or page.locator("[data-filter-topic]").input_value()):
            raise AssertionError(f"{width}px unregistered Winter Topic created art")
        print(f"Winter Topic Hero {width}px: approved/history/fallback PASS")
    finally:
        page.close()

def advent_case(browser, origin: str, width: int) -> None:
    """#619: verified Advent art, browsing and Back/Forward transitions."""
    page = browser.new_page(viewport={"width": width, "height": 1000})
    try:
        for suffix, payload in (
            ("catalog.json", CATALOG),
            ("categories.json", CATEGORIES_FIXTURE),
            ("topics.json", TOPICS),
        ):
            page.route("**/" + suffix, lambda route, _request, data=payload: route.fulfill(
                status=200, content_type="application/json",
                body=json.dumps(data, ensure_ascii=False),
            ))
        page.goto(origin + "/index.html?topic=advent&campaign=hero-qa",
                  wait_until="domcontentloaded")
        assert_reviewed_advent(page, width)
        chooser = page.locator("[data-filter-topic]")
        label = page.locator('label[for="filter-topic"]')
        if (not label.is_visible() or label.inner_text().strip() != "Thema"
                or chooser.evaluate("el => el.tagName") != "SELECT"):
            raise AssertionError(f"{width}px Advent native Thema selector missing")
        control = topic_control(page)
        control.focus()
        if not control.evaluate("el => document.activeElement === el"):
            raise AssertionError(f"{width}px Advent keyboard focus missing")
        choose_topic(page, "einsatzfahrzeuge")
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_advent(page, width)
        page.go_forward()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        choose_topic(page, "fasching")
        assert_reviewed_fasching(page, width)
        page.go_back()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_advent(page, width)
        choose_topic(page, "")
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px Advent art leaked into unfiltered home")
        page.goto(origin + "/index.html?topic=unknown-advent",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px invalid Advent topic fabricated a Hero")
        # Source-approved art cannot register a Topic absent from runtime.
        page.unroute("**/topics.json")
        no_advent = dict(TOPICS)
        no_advent["topics"] = [
            item for item in TOPICS["topics"] if item["id"] != "advent"
        ]
        page.route("**/topics.json", lambda route, _request: route.fulfill(
            status=200, content_type="application/json",
            body=json.dumps(no_advent, ensure_ascii=False),
        ))
        page.goto(origin + "/index.html?topic=advent",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()
                or page.locator("[data-filter-topic]").input_value()):
            raise AssertionError(f"{width}px unregistered Advent Topic created art")
        print(f"Advent Topic Hero {width}px: approved/history/fallback PASS")
    finally:
        page.close()

def obst_case(browser, origin: str, width: int) -> None:
    """#645: verified Obst art, browsing and Back/Forward transitions."""
    page = browser.new_page(viewport={"width": width, "height": 1000})
    try:
        for suffix, payload in (
            ("catalog.json", CATALOG),
            ("categories.json", CATEGORIES_FIXTURE),
            ("topics.json", TOPICS),
        ):
            page.route("**/" + suffix, lambda route, _request, data=payload: route.fulfill(
                status=200, content_type="application/json",
                body=json.dumps(data, ensure_ascii=False),
            ))
        page.goto(origin + "/index.html?topic=obst&campaign=hero-qa",
                  wait_until="domcontentloaded")
        assert_reviewed_obst(page, width)
        card = page.locator('.coloring-card[data-title="Obst-Motiv"] a.preview-image').first
        card.wait_for(state="visible")
        if card.get_attribute("href") != "detail.html?id=6450001":
            raise AssertionError(f"{width}px Obst detail link mismatch")
        card.click()
        page.wait_for_function(
            """() => document.querySelector('[data-action-print]')
            ?.getAttribute('href') === 'print.html?id=6450001'"""
        )
        if not page.locator("[data-action-print]").is_visible():
            raise AssertionError(f"{width}px Obst print action missing")
        page.go_back()
        assert_reviewed_obst(page, width)
        chooser = page.locator("[data-filter-topic]")
        label = page.locator('label[for="filter-topic"]')
        if (not label.is_visible() or label.inner_text().strip() != "Thema"
                or chooser.evaluate("el => el.tagName") != "SELECT"):
            raise AssertionError(f"{width}px Obst native Thema selector missing")
        control = topic_control(page)
        control.focus()
        if not control.evaluate("el => document.activeElement === el"):
            raise AssertionError(f"{width}px Obst keyboard focus missing")
        choose_topic(page, "einsatzfahrzeuge")
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_obst(page, width)
        page.go_forward()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        choose_topic(page, "fasching")
        assert_reviewed_fasching(page, width)
        page.go_back()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_obst(page, width)
        choose_topic(page, "")
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px Obst art leaked into unfiltered home")
        page.goto(origin + "/index.html?topic=unknown-obst",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px invalid Obst topic fabricated a Hero")
        # Source-approved art cannot register a Topic absent from runtime.
        page.unroute("**/topics.json")
        no_obst = dict(TOPICS)
        no_obst["topics"] = [
            item for item in TOPICS["topics"] if item["id"] != "obst"
        ]
        page.route("**/topics.json", lambda route, _request: route.fulfill(
            status=200, content_type="application/json",
            body=json.dumps(no_obst, ensure_ascii=False),
        ))
        page.goto(origin + "/index.html?topic=obst",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()
                or page.locator("[data-filter-topic]").input_value()):
            raise AssertionError(f"{width}px unregistered Obst Topic created art")
        print(f"Obst Topic Hero {width}px: approved/history/fallback PASS")
    finally:
        page.close()

def gemuese_case(browser, origin: str, width: int) -> None:
    """#647: verified Gemüse art, browsing and Back/Forward transitions."""
    page = browser.new_page(viewport={"width": width, "height": 1000})
    try:
        for suffix, payload in (
            ("catalog.json", CATALOG),
            ("categories.json", CATEGORIES_FIXTURE),
            ("topics.json", TOPICS),
        ):
            page.route("**/" + suffix, lambda route, _request, data=payload: route.fulfill(
                status=200, content_type="application/json",
                body=json.dumps(data, ensure_ascii=False),
            ))
        page.goto(origin + "/index.html?topic=gemuese&campaign=hero-qa",
                  wait_until="domcontentloaded")
        assert_reviewed_gemuese(page, width)
        card = page.locator('.coloring-card[data-title="Gemüse-Motiv"] a.preview-image').first
        card.wait_for(state="visible")
        if card.get_attribute("href") != "detail.html?id=6470001":
            raise AssertionError(f"{width}px Gemüse detail link mismatch")
        card.click()
        page.wait_for_function(
            """() => document.querySelector('[data-action-print]')
            ?.getAttribute('href') === 'print.html?id=6470001'"""
        )
        if not page.locator("[data-action-print]").is_visible():
            raise AssertionError(f"{width}px Gemüse print action missing")
        page.go_back()
        assert_reviewed_gemuese(page, width)
        chooser = page.locator("[data-filter-topic]")
        label = page.locator('label[for="filter-topic"]')
        if (not label.is_visible() or label.inner_text().strip() != "Thema"
                or chooser.evaluate("el => el.tagName") != "SELECT"):
            raise AssertionError(f"{width}px Gemüse native Thema selector missing")
        control = topic_control(page)
        control.focus()
        if not control.evaluate("el => document.activeElement === el"):
            raise AssertionError(f"{width}px Gemüse keyboard focus missing")
        choose_topic(page, "einsatzfahrzeuge")
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_gemuese(page, width)
        page.go_forward()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        choose_topic(page, "fasching")
        assert_reviewed_fasching(page, width)
        page.go_back()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_gemuese(page, width)
        choose_topic(page, "")
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px Gemüse art leaked into unfiltered home")
        page.goto(origin + "/index.html?topic=unknown-gemuese",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px invalid Gemüse topic fabricated a Hero")
        # Source-approved art cannot register a Topic absent from runtime.
        page.unroute("**/topics.json")
        no_gemuese = dict(TOPICS)
        no_gemuese["topics"] = [
            item for item in TOPICS["topics"] if item["id"] != "gemuese"
        ]
        page.route("**/topics.json", lambda route, _request: route.fulfill(
            status=200, content_type="application/json",
            body=json.dumps(no_gemuese, ensure_ascii=False),
        ))
        page.goto(origin + "/index.html?topic=gemuese",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()
                or page.locator("[data-filter-topic]").input_value()):
            raise AssertionError(f"{width}px unregistered Gemüse Topic created art")
        print(f"Gemüse Topic Hero {width}px: approved/history/fallback PASS")
    finally:
        page.close()

def fasching_case(browser, origin: str, width: int) -> None:
    """#649: verified Fasching art, browsing and Back/Forward transitions."""
    page = browser.new_page(viewport={"width": width, "height": 1000})
    try:
        # Freeze only this fixture's Date inside the real Fasching window.
        page.clock.set_fixed_time(datetime(2027, 2, 10, 12, 0, tzinfo=timezone.utc))
        for suffix, payload in (
            ("catalog.json", CATALOG),
            ("categories.json", CATEGORIES_FIXTURE),
            ("topics.json", TOPICS),
        ):
            page.route("**/" + suffix, lambda route, _request, data=payload: route.fulfill(
                status=200, content_type="application/json",
                body=json.dumps(data, ensure_ascii=False),
            ))
        page.goto(origin + "/index.html?topic=fasching&campaign=hero-qa",
                  wait_until="domcontentloaded")
        assert_reviewed_fasching(page, width)
        card = page.locator('.coloring-card[data-title="Fasching-Motiv"] a.preview-image').first
        card.wait_for(state="visible")
        if card.get_attribute("href") != "detail.html?id=6490001":
            raise AssertionError(f"{width}px Fasching detail link mismatch")
        card.click()
        page.wait_for_function(
            """() => document.querySelector('[data-action-print]')
            ?.getAttribute('href') === 'print.html?id=6490001'"""
        )
        if not page.locator("[data-action-print]").is_visible():
            raise AssertionError(f"{width}px Fasching print action missing")
        page.go_back()
        assert_reviewed_fasching(page, width)
        chooser = page.locator("[data-filter-topic]")
        label = page.locator('label[for="filter-topic"]')
        if (not label.is_visible() or label.inner_text().strip() != "Thema"
                or chooser.evaluate("el => el.tagName") != "SELECT"):
            raise AssertionError(f"{width}px Fasching native Thema selector missing")
        control = topic_control(page)
        control.focus()
        if not control.evaluate("el => document.activeElement === el"):
            raise AssertionError(f"{width}px Fasching keyboard focus missing")
        choose_topic(page, "einsatzfahrzeuge")
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_fasching(page, width)
        page.go_forward()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        choose_topic(page, "muttertag")
        assert_reviewed_muttertag(page, width)
        page.go_back()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_fasching(page, width)
        choose_topic(page, "")
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px Fasching art leaked into unfiltered home")
        page.goto(origin + "/index.html?topic=unknown-fasching",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px invalid Fasching topic fabricated a Hero")
        # Source-approved art cannot register a Topic absent from runtime.
        page.unroute("**/topics.json")
        no_fasching = dict(TOPICS)
        no_fasching["topics"] = [
            item for item in TOPICS["topics"] if item["id"] != "fasching"
        ]
        page.route("**/topics.json", lambda route, _request: route.fulfill(
            status=200, content_type="application/json",
            body=json.dumps(no_fasching, ensure_ascii=False),
        ))
        page.goto(origin + "/index.html?topic=fasching",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()
                or page.locator("[data-filter-topic]").input_value()):
            raise AssertionError(f"{width}px unregistered Fasching Topic created art")
        print(f"Fasching Topic Hero {width}px: approved/history/fallback PASS")
    finally:
        page.close()

def fruehling_case(browser, origin: str, width: int) -> None:
    """#651: verified Frühling art, browsing and Back/Forward transitions."""
    page = browser.new_page(viewport={"width": width, "height": 1000})
    try:
        # Freeze only this fixture's Date inside the real Frühling window.
        page.clock.set_fixed_time(datetime(2027, 4, 10, 12, 0, tzinfo=timezone.utc))
        for suffix, payload in (
            ("catalog.json", CATALOG),
            ("categories.json", CATEGORIES_FIXTURE),
            ("topics.json", TOPICS),
        ):
            page.route("**/" + suffix, lambda route, _request, data=payload: route.fulfill(
                status=200, content_type="application/json",
                body=json.dumps(data, ensure_ascii=False),
            ))
        page.goto(origin + "/index.html?topic=fruehling&campaign=hero-qa",
                  wait_until="domcontentloaded")
        assert_reviewed_fruehling(page, width)
        card = page.locator('.coloring-card[data-title="Frühling-Motiv"] a.preview-image').first
        card.wait_for(state="visible")
        if card.get_attribute("href") != "detail.html?id=6510001":
            raise AssertionError(f"{width}px Frühling detail link mismatch")
        card.click()
        page.wait_for_function(
            """() => document.querySelector('[data-action-print]')
            ?.getAttribute('href') === 'print.html?id=6510001'"""
        )
        if not page.locator("[data-action-print]").is_visible():
            raise AssertionError(f"{width}px Frühling print action missing")
        page.go_back()
        assert_reviewed_fruehling(page, width)
        chooser = page.locator("[data-filter-topic]")
        label = page.locator('label[for="filter-topic"]')
        if (not label.is_visible() or label.inner_text().strip() != "Thema"
                or chooser.evaluate("el => el.tagName") != "SELECT"):
            raise AssertionError(f"{width}px Frühling native Thema selector missing")
        control = topic_control(page)
        control.focus()
        if not control.evaluate("el => document.activeElement === el"):
            raise AssertionError(f"{width}px Frühling keyboard focus missing")
        choose_topic(page, "einsatzfahrzeuge")
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_fruehling(page, width)
        page.go_forward()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        choose_topic(page, "fasching")
        assert_reviewed_fasching(page, width)
        page.go_back()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_fruehling(page, width)
        choose_topic(page, "")
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px Frühling art leaked into unfiltered home")
        page.goto(origin + "/index.html?topic=unknown-fruehling",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px invalid Frühling topic fabricated a Hero")
        # Source-approved art cannot register a Topic absent from runtime.
        page.unroute("**/topics.json")
        no_fruehling = dict(TOPICS)
        no_fruehling["topics"] = [
            item for item in TOPICS["topics"] if item["id"] != "fruehling"
        ]
        page.route("**/topics.json", lambda route, _request: route.fulfill(
            status=200, content_type="application/json",
            body=json.dumps(no_fruehling, ensure_ascii=False),
        ))
        page.goto(origin + "/index.html?topic=fruehling",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()
                or page.locator("[data-filter-topic]").input_value()):
            raise AssertionError(f"{width}px unregistered Frühling Topic created art")
        print(f"Frühling Topic Hero {width}px: approved/history/fallback PASS")
    finally:
        page.close()

def ostern_case(browser, origin: str, width: int) -> None:
    """#653: verified Ostern art, browsing and Back/Forward transitions."""
    page = browser.new_page(viewport={"width": width, "height": 1000})
    try:
        # Freeze only this fixture's Date inside the real Ostern window.
        page.clock.set_fixed_time(datetime(2027, 4, 4, 12, 0, tzinfo=timezone.utc))
        for suffix, payload in (
            ("catalog.json", CATALOG),
            ("categories.json", CATEGORIES_FIXTURE),
            ("topics.json", TOPICS),
        ):
            page.route("**/" + suffix, lambda route, _request, data=payload: route.fulfill(
                status=200, content_type="application/json",
                body=json.dumps(data, ensure_ascii=False),
            ))
        page.goto(origin + "/index.html?topic=ostern&campaign=hero-qa",
                  wait_until="domcontentloaded")
        assert_reviewed_ostern(page, width)
        card = page.locator('.coloring-card[data-title="Ostern-Motiv"] a.preview-image').first
        card.wait_for(state="visible")
        if card.get_attribute("href") != "detail.html?id=6530001":
            raise AssertionError(f"{width}px Ostern detail link mismatch")
        card.click()
        page.wait_for_function(
            """() => document.querySelector('[data-action-print]')
            ?.getAttribute('href') === 'print.html?id=6530001'"""
        )
        if not page.locator("[data-action-print]").is_visible():
            raise AssertionError(f"{width}px Ostern print action missing")
        page.go_back()
        assert_reviewed_ostern(page, width)
        chooser = page.locator("[data-filter-topic]")
        label = page.locator('label[for="filter-topic"]')
        if (not label.is_visible() or label.inner_text().strip() != "Thema"
                or chooser.evaluate("el => el.tagName") != "SELECT"):
            raise AssertionError(f"{width}px Ostern native Thema selector missing")
        control = topic_control(page)
        control.focus()
        if not control.evaluate("el => document.activeElement === el"):
            raise AssertionError(f"{width}px Ostern keyboard focus missing")
        choose_topic(page, "einsatzfahrzeuge")
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_ostern(page, width)
        page.go_forward()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        choose_topic(page, "fasching")
        assert_reviewed_fasching(page, width)
        page.go_back()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_ostern(page, width)
        choose_topic(page, "")
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px Ostern art leaked into unfiltered home")
        page.goto(origin + "/index.html?topic=unknown-ostern",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px invalid Ostern topic fabricated a Hero")
        # Source-approved art cannot register a Topic absent from runtime.
        page.unroute("**/topics.json")
        no_ostern = dict(TOPICS)
        no_ostern["topics"] = [
            item for item in TOPICS["topics"] if item["id"] != "ostern"
        ]
        page.route("**/topics.json", lambda route, _request: route.fulfill(
            status=200, content_type="application/json",
            body=json.dumps(no_ostern, ensure_ascii=False),
        ))
        page.goto(origin + "/index.html?topic=ostern",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()
                or page.locator("[data-filter-topic]").input_value()):
            raise AssertionError(f"{width}px unregistered Ostern Topic created art")
        print(f"Ostern Topic Hero {width}px: approved/history/fallback PASS")
    finally:
        page.close()

def muttertag_case(browser, origin: str, width: int) -> None:
    """#655: verified Muttertag art, browsing and Back/Forward transitions."""
    page = browser.new_page(viewport={"width": width, "height": 1000})
    try:
        # Freeze only this fixture's Date inside the real Muttertag window.
        page.clock.set_fixed_time(datetime(2027, 5, 9, 12, 0, tzinfo=timezone.utc))
        for suffix, payload in (
            ("catalog.json", CATALOG),
            ("categories.json", CATEGORIES_FIXTURE),
            ("topics.json", TOPICS),
        ):
            page.route("**/" + suffix, lambda route, _request, data=payload: route.fulfill(
                status=200, content_type="application/json",
                body=json.dumps(data, ensure_ascii=False),
            ))
        page.goto(origin + "/index.html?topic=muttertag&campaign=hero-qa",
                  wait_until="domcontentloaded")
        assert_reviewed_muttertag(page, width)
        card = page.locator('.coloring-card[data-title="Muttertag-Motiv"] a.preview-image').first
        card.wait_for(state="visible")
        if card.get_attribute("href") != "detail.html?id=6550001":
            raise AssertionError(f"{width}px Muttertag detail link mismatch")
        card.click()
        page.wait_for_function(
            """() => document.querySelector('[data-action-print]')
            ?.getAttribute('href') === 'print.html?id=6550001'"""
        )
        if not page.locator("[data-action-print]").is_visible():
            raise AssertionError(f"{width}px Muttertag print action missing")
        page.go_back()
        assert_reviewed_muttertag(page, width)
        chooser = page.locator("[data-filter-topic]")
        label = page.locator('label[for="filter-topic"]')
        if (not label.is_visible() or label.inner_text().strip() != "Thema"
                or chooser.evaluate("el => el.tagName") != "SELECT"):
            raise AssertionError(f"{width}px Muttertag native Thema selector missing")
        control = topic_control(page)
        control.focus()
        if not control.evaluate("el => document.activeElement === el"):
            raise AssertionError(f"{width}px Muttertag keyboard focus missing")
        choose_topic(page, "einsatzfahrzeuge")
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_muttertag(page, width)
        page.go_forward()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        choose_topic(page, "fasching")
        assert_reviewed_fasching(page, width)
        page.go_back()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_muttertag(page, width)
        choose_topic(page, "")
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px Muttertag art leaked into unfiltered home")
        page.goto(origin + "/index.html?topic=unknown-muttertag",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px invalid Muttertag topic fabricated a Hero")
        # Source-approved art cannot register a Topic absent from runtime.
        page.unroute("**/topics.json")
        no_muttertag = dict(TOPICS)
        no_muttertag["topics"] = [
            item for item in TOPICS["topics"] if item["id"] != "muttertag"
        ]
        page.route("**/topics.json", lambda route, _request: route.fulfill(
            status=200, content_type="application/json",
            body=json.dumps(no_muttertag, ensure_ascii=False),
        ))
        page.goto(origin + "/index.html?topic=muttertag",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()
                or page.locator("[data-filter-topic]").input_value()):
            raise AssertionError(f"{width}px unregistered Muttertag Topic created art")
        print(f"Muttertag Topic Hero {width}px: approved/history/fallback PASS")
    finally:
        page.close()

def sommer_case(browser, origin: str, width: int) -> None:
    """#657: verified Sommer art, browsing and Back/Forward transitions."""
    page = browser.new_page(viewport={"width": width, "height": 1000})
    try:
        # Freeze only this fixture's Date inside the real Sommer window.
        page.clock.set_fixed_time(datetime(2027, 7, 1, 12, 0, tzinfo=timezone.utc))
        for suffix, payload in (
            ("catalog.json", CATALOG),
            ("categories.json", CATEGORIES_FIXTURE),
            ("topics.json", TOPICS),
        ):
            page.route("**/" + suffix, lambda route, _request, data=payload: route.fulfill(
                status=200, content_type="application/json",
                body=json.dumps(data, ensure_ascii=False),
            ))
        page.goto(origin + "/index.html?topic=sommer&campaign=hero-qa",
                  wait_until="domcontentloaded")
        assert_reviewed_sommer(page, width)
        card = page.locator('.coloring-card[data-title="Sommer-Motiv"] a.preview-image').first
        card.wait_for(state="visible")
        if card.get_attribute("href") != "detail.html?id=6570001":
            raise AssertionError(f"{width}px Sommer detail link mismatch")
        card.click()
        page.wait_for_function(
            """() => document.querySelector('[data-action-print]')
            ?.getAttribute('href') === 'print.html?id=6570001'"""
        )
        if not page.locator("[data-action-print]").is_visible():
            raise AssertionError(f"{width}px Sommer print action missing")
        page.go_back()
        assert_reviewed_sommer(page, width)
        chooser = page.locator("[data-filter-topic]")
        label = page.locator('label[for="filter-topic"]')
        if (not label.is_visible() or label.inner_text().strip() != "Thema"
                or chooser.evaluate("el => el.tagName") != "SELECT"):
            raise AssertionError(f"{width}px Sommer native Thema selector missing")
        control = topic_control(page)
        control.focus()
        if not control.evaluate("el => document.activeElement === el"):
            raise AssertionError(f"{width}px Sommer keyboard focus missing")
        choose_topic(page, "einsatzfahrzeuge")
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_sommer(page, width)
        page.go_forward()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        choose_topic(page, "fasching")
        assert_reviewed_fasching(page, width)
        page.go_back()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_sommer(page, width)
        choose_topic(page, "")
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px Sommer art leaked into unfiltered home")
        page.goto(origin + "/index.html?topic=unknown-sommer",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px invalid Sommer topic fabricated a Hero")
        # Source-approved art cannot register a Topic absent from runtime.
        page.unroute("**/topics.json")
        no_sommer = dict(TOPICS)
        no_sommer["topics"] = [
            item for item in TOPICS["topics"] if item["id"] != "sommer"
        ]
        page.route("**/topics.json", lambda route, _request: route.fulfill(
            status=200, content_type="application/json",
            body=json.dumps(no_sommer, ensure_ascii=False),
        ))
        page.goto(origin + "/index.html?topic=sommer",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()
                or page.locator("[data-filter-topic]").input_value()):
            raise AssertionError(f"{width}px unregistered Sommer Topic created art")
        print(f"Sommer Topic Hero {width}px: approved/history/fallback PASS")
    finally:
        page.close()

def halloween_case(browser, origin: str, width: int) -> None:
    """#705: verified Halloween art, browsing and Back/Forward transitions."""
    page = browser.new_page(viewport={"width": width, "height": 1000})
    try:
        # Freeze only this fixture's Date inside the real Halloween window.
        page.clock.set_fixed_time(datetime(2027, 10, 15, 12, 0, tzinfo=timezone.utc))
        for suffix, payload in (
            ("catalog.json", CATALOG),
            ("categories.json", CATEGORIES_FIXTURE),
            ("topics.json", TOPICS),
        ):
            page.route("**/" + suffix, lambda route, _request, data=payload: route.fulfill(
                status=200, content_type="application/json",
                body=json.dumps(data, ensure_ascii=False),
            ))
        page.goto(origin + "/index.html?topic=halloween&campaign=hero-qa",
                  wait_until="domcontentloaded")
        assert_reviewed_halloween(page, width)
        card = page.locator('.coloring-card[data-title="Halloween-Motiv"] a.preview-image').first
        card.wait_for(state="visible")
        if card.get_attribute("href") != "detail.html?id=7050001":
            raise AssertionError(f"{width}px Halloween detail link mismatch")
        card.click()
        page.wait_for_function(
            """() => document.querySelector('[data-action-print]')
            ?.getAttribute('href') === 'print.html?id=7050001'"""
        )
        if not page.locator("[data-action-print]").is_visible():
            raise AssertionError(f"{width}px Halloween print action missing")
        page.go_back()
        assert_reviewed_halloween(page, width)
        chooser = page.locator("[data-filter-topic]")
        label = page.locator('label[for="filter-topic"]')
        if (not label.is_visible() or label.inner_text().strip() != "Thema"
                or chooser.evaluate("el => el.tagName") != "SELECT"):
            raise AssertionError(f"{width}px Halloween native Thema selector missing")
        control = topic_control(page)
        control.focus()
        if not control.evaluate("el => document.activeElement === el"):
            raise AssertionError(f"{width}px Halloween keyboard focus missing")
        choose_topic(page, "einsatzfahrzeuge")
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_halloween(page, width)
        page.go_forward()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        choose_topic(page, "fasching")
        assert_reviewed_fasching(page, width)
        page.go_back()
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        page.go_back()
        assert_reviewed_halloween(page, width)
        choose_topic(page, "")
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px Halloween art leaked into unfiltered home")
        page.goto(origin + "/index.html?topic=unknown-halloween",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()):
            raise AssertionError(f"{width}px invalid Halloween topic fabricated a Hero")
        # Source-approved art cannot register a Topic absent from runtime.
        page.unroute("**/topics.json")
        no_halloween = dict(TOPICS)
        no_halloween["topics"] = [
            item for item in TOPICS["topics"] if item["id"] != "halloween"
        ]
        page.route("**/topics.json", lambda route, _request: route.fulfill(
            status=200, content_type="application/json",
            body=json.dumps(no_halloween, ensure_ascii=False),
        ))
        page.goto(origin + "/index.html?topic=halloween",
                  wait_until="domcontentloaded")
        page.wait_for_function(
            "() => document.querySelector('[data-filter-topic]')?.disabled === false"
        )
        if (page.locator("[data-focused-topic-art] img").count()
                or page.locator("[data-focused-topic-hero]").is_visible()
                or not page.locator("#hero").is_visible()
                or page.locator("[data-filter-topic]").input_value()):
            raise AssertionError(f"{width}px unregistered Halloween Topic created art")
        print(f"Halloween Topic Hero {width}px: approved/history/fallback PASS")
    finally:
        page.close()

def assert_accessibility_context(browser, origin: str, width: int,
                                 dpr: int, forced: bool) -> None:
    """#610: independent DPR/forced-color coverage, not native browser zoom."""
    context = browser.new_context(
        viewport={"width": width, "height": 1000},
        device_scale_factor=dpr,
        forced_colors="active" if forced else "none",
    )
    page = context.new_page()
    mode = f"{width}px DPR={dpr} forced-colors={forced}"
    try:
        for suffix, payload in (
            ("catalog.json", CATALOG),
            ("categories.json", CATEGORIES_FIXTURE),
            ("topics.json", TOPICS),
        ):
            page.route("**/" + suffix, lambda route, _request, data=payload: route.fulfill(
                status=200, content_type="application/json",
                body=json.dumps(data, ensure_ascii=False),
            ))

        def check_page(expected_image: str) -> None:
            metrics = page.evaluate("""() => ({
                width: innerWidth,
                dpr: devicePixelRatio,
                forced: matchMedia('(forced-colors: active)').matches,
                doc: document.documentElement.scrollWidth,
                body: document.body.scrollWidth,
            })""")
            if (metrics["width"] != width or metrics["dpr"] != dpr
                    or metrics["forced"] != forced
                    or metrics["doc"] > width + 1 or metrics["body"] > width + 1):
                raise AssertionError(f"{mode}: viewport/mode/overflow drift {metrics}")
            hero = page.locator(".page-hero:visible").first
            image = page.locator(expected_image)
            if not hero.is_visible() or image.count() != 1 or not image.is_visible():
                raise AssertionError(f"{mode}: approved Hero/image missing")
            page.wait_for_function(
                """selector => {
                  const img = document.querySelector(selector);
                  return img && img.complete && img.naturalWidth > 0;
                }""", arg=expected_image,
            )
            if not (image.get_attribute("alt") or "").strip():
                raise AssertionError(f"{mode}: approved Hero image lost alt text")
            assert_inside_viewport(page, ".page-hero:visible", width)
            assert_inside_viewport(page, expected_image, width)
            if forced:
                appearance = hero.evaluate(
                    """el => {
                      const style = getComputedStyle(el);
                      return {color: style.color, background: style.backgroundColor};
                    }"""
                )
                mask = image.evaluate("el => getComputedStyle(el).maskImage")
                if (appearance["color"] == appearance["background"]
                        or appearance["background"] == "rgba(0, 0, 0, 0)"
                        or mask != "none"):
                    raise AssertionError(
                        f"{mode}: unreadable forced colors/masked artwork "
                        f"{appearance}, mask={mask}"
                    )

        for route, selector in (
            ("/index.html", "#hero .page-hero-art img"),
            ("/herbst.html", ".page-hero--static .page-hero-art img"),
            ("/fahrzeuge.html", ".page-hero--category .page-hero-art img"),
        ):
            page.goto(origin + route, wait_until="domcontentloaded")
            check_page(selector)
            if page.locator("main h1:visible").count() != 1:
                raise AssertionError(f"{mode}: static/home H1 count on {route}")

        page.goto(origin + "/index.html?topic=bauernhof&campaign=hero-qa",
                  wait_until="domcontentloaded")
        assert_reviewed_bauernhof(page, width)
        check_page("[data-focused-topic-art] img")
        selector = page.locator("[data-filter-topic]")
        label = page.locator('label[for="filter-topic"]')
        if (not label.is_visible()
                or label.inner_text().strip() != "Thema"
                or selector.evaluate("el => el.tagName") != "SELECT"):
            raise AssertionError(f"{mode}: native Thema control/label missing")
        control = topic_control(page)
        if not control.is_visible():
            raise AssertionError(f"{mode}: Thema control not visible")
        bounds = control.bounding_box()
        if not bounds or bounds["height"] < 44:
            raise AssertionError(f"{mode}: Thema touch target below 44px")
        control.focus()
        if not control.evaluate("el => document.activeElement === el"):
            raise AssertionError(f"{mode}: Thema keyboard focus missing")
        choose_topic(page, "einsatzfahrzeuge")
        assert_label_only(page, width, "einsatzfahrzeuge", "Einsatzfahrzeuge")
        if page.locator("[data-focused-topic-art] img").count():
            raise AssertionError(f"{mode}: stale image in label-only fallback")
        print(f"PASS Hero context {mode}: home/static/managed/fallback")
    finally:
        context.close()


def main() -> None:
    from playwright.sync_api import sync_playwright

    with server() as port, sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            origin = f"http://127.0.0.1:{port}"
            for width in WIDTHS:
                case(browser, origin, width)
            for width in (320, 390, 412, 768, 1440):
                sport_case(browser, origin, width)
            for width in (320, 390, 412, 768, 1440):
                einhoerner_case(browser, origin, width)
            for width in (320, 390, 412, 768, 1440):
                weihnachten_case(browser, origin, width)
            for width in (320, 390, 412, 768, 1440):
                blumen_case(browser, origin, width)
            for width in (320, 390, 412, 768, 1440):
                dinosaurier_case(browser, origin, width)
            for width in (320, 390, 412, 768, 1440):
                bauernhof_case(browser, origin, width)
            for width in (320, 390, 412, 768, 1440):
                weltraum_case(browser, origin, width)
            for width in (320, 390, 412, 768, 1440):
                meerestiere_case(browser, origin, width)
            for width in (320, 390, 412, 768, 1440):
                winter_case(browser, origin, width)
            for width in (320, 390, 412, 768, 1440):
                advent_case(browser, origin, width)
            for width in (320, 390, 412, 768, 1440):
                obst_case(browser, origin, width)
            for width in (320, 390, 412, 768, 1440):
                gemuese_case(browser, origin, width)
            for width in (320, 390, 412, 768, 1440):
                fasching_case(browser, origin, width)
            for width in (320, 390, 412, 768, 1440):
                fruehling_case(browser, origin, width)
            for width in (320, 390, 412, 768, 1440):
                ostern_case(browser, origin, width)
            for width in (320, 390, 412, 768, 1440):
                muttertag_case(browser, origin, width)
            for width in (320, 390, 412, 768, 1440):
                sommer_case(browser, origin, width)
            for width in (320, 390, 412, 768, 1440):
                halloween_case(browser, origin, width)
            # Representative mode checks are deliberately separate from the full matrix.
            for width in (390, 721, 1440):
                assert_accessibility_context(browser, origin, width, dpr=2, forced=False)
            for width in (390, 721):
                assert_accessibility_context(browser, origin, width, dpr=1, forced=True)
        finally:
            browser.close()


if __name__ == "__main__":
    main()
