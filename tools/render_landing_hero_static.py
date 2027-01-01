#!/usr/bin/env python3
"""Generate the source-visible static Hero image fragments from approved art.

This is not a route generator. The reviewed HTML owns editorial copy, SEO,
breadcrumbs and gallery content. The validated source manifest owns art (#584).
"""
from __future__ import annotations

import argparse
from html import escape
from pathlib import Path
import re
import sys

from validate_landing_hero_manifest import (
    ManifestValidationError, ROOT, validate_manifest_text,
)

TARGETS = (
    ("categories", "fahrzeuge", "fahrzeuge.html",
     '        <div class="page-hero-art">\n'),
    ("topics", "herbst", "herbst.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "halloween", "halloween.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "weihnachten", "weihnachten.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "winter", "winter.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "advent", "advent.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "sommer", "sommer.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "fruehling", "fruehling.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "ostern", "ostern.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "blumen", "blumen.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "sport", "sport.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "einhoerner", "einhoerner.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "dinosaurier", "dinosaurier.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "bauernhof", "bauernhof.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "obst", "obst.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "gemuese", "gemuese.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "meerestiere", "meerestiere.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "weltraum", "weltraum.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "zahlen-lernen", "zahlen-lernen.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "wildtiere", "wildtiere.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "buchstaben", "buchstaben.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "sankt-martin", "sankt-martin.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "menschen", "menschen.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "haustiere", "haustiere.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "blockwelt", "blockwelt.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "berufe", "berufe.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "ausschneiden", "ausschneiden.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "tanzen", "tanzen.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "autos", "autos.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "drachen", "drachen.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "baufahrzeuge", "baufahrzeuge.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "deutschland", "deutschland.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "babys", "babys.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "maerchen", "maerchen.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "wetter", "wetter.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "einsatzfahrzeuge", "einsatzfahrzeuge.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "verkehrsmittel", "verkehrsmittel.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "nikolaus", "nikolaus.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "kuchen-suesses", "kuchen-suesses.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "lesen", "lesen.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "schulanfang", "schulanfang.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "fasching", "fasching.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
    ("topics", "muttertag", "muttertag.html",
     '        <div class="topic-landing-art page-hero-art" data-topic-landing-art>\n'),
)


def marker(namespace: str, slug: str, edge: str) -> str:
    return f"        <!-- landing-hero:{namespace}.{slug}:{edge} -->\n"


def image_fragment(record: dict) -> str:
    return (
        f'          <img src="{escape(record["image"], quote=True)}"\n'
        f'               alt="{escape(record["alt"], quote=True)}"\n'
        f'               width="{record["width"]}" height="{record["height"]}" '
        'decoding="async" fetchpriority="high">\n'
    )


def render_page(markup: str, namespace: str, slug: str,
                record: dict, wrapper: str) -> str:
    """Change only the marked img fragment, with exact marker/wrapper guards."""
    start, end = marker(namespace, slug, "start"), marker(namespace, slug, "end")
    if markup.count(start) != 1 or markup.count(end) != 1:
        raise ManifestValidationError(slug + ": missing or duplicate Hero markers")
    existing_markers = re.findall(
        r"(?m)^        <!-- landing-hero:[^\n]+ -->\n", markup
    )
    if existing_markers != [start, end]:
        raise ManifestValidationError(slug + ": unrelated or reordered Hero markers")
    if markup.count(wrapper) != 1:
        raise ManifestValidationError(slug + ": missing or duplicate art wrapper")
    start_at = markup.index(start)
    if start_at != markup.index(wrapper) + len(wrapper):
        raise ManifestValidationError(slug + ": Hero marker is outside art wrapper")
    content_at = start_at + len(start)
    end_at = markup.index(end)
    if end_at < content_at or not markup[end_at + len(end):].startswith("        </div>\n"):
        raise ManifestValidationError(slug + ": malformed Hero fragment boundary")
    old_fragment = markup[content_at:end_at]
    if old_fragment.count("<img ") != 1 or "</" in old_fragment:
        raise ManifestValidationError(slug + ": unexpected existing art markup")
    return markup[:content_at] + image_fragment(record) + markup[end_at:]


def build_pages(root: Path = ROOT) -> dict[str, str]:
    """Validate complete reviewed metadata and all existing static pages."""
    root = Path(root)
    data = validate_manifest_text(
        (root / "metadata/landing-hero.v1.json").read_text(encoding="utf-8"),
        root,
    )
    if set(data["categories"]) != {"fahrzeuge"} or not {"herbst", "halloween", "weihnachten", "winter", "advent", "sommer", "fruehling", "ostern", "blumen", "sport", "einhoerner", "dinosaurier", "bauernhof", "obst", "gemuese", "meerestiere", "weltraum", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge", "deutschland", "babys", "maerchen", "wetter", "einsatzfahrzeuge", "verkehrsmittel", "nikolaus", "kuchen-suesses", "lesen", "schulanfang", "fasching", "muttertag"} <= set(data["topics"]):
        raise ManifestValidationError("missing approved indexed Hero records")
    # Other source-approved Topics may be browse-only. This generator must
    # never infer or create their indexable HTML routes.
    for slug in data["topics"]:
        if slug in ("herbst", "halloween", "weihnachten", "winter", "advent", "sommer", "fruehling", "ostern", "blumen", "sport", "einhoerner", "dinosaurier", "bauernhof", "obst", "gemuese", "meerestiere", "weltraum", "zahlen-lernen", "wildtiere", "buchstaben", "sankt-martin", "menschen", "haustiere", "blockwelt", "berufe", "ausschneiden", "tanzen", "autos", "drachen", "baufahrzeuge", "deutschland", "babys", "maerchen", "wetter", "einsatzfahrzeuge", "verkehrsmittel", "nikolaus", "kuchen-suesses", "lesen", "schulanfang", "fasching", "muttertag"):
            continue
        page = root / (slug + ".html")
        if page.exists() or page.is_symlink():
            raise ManifestValidationError(
                slug + ": unexpected indexed Topic requires separate review"
            )
    output = {}
    for namespace, slug, name, wrapper in TARGETS:
        source = (root / name).read_text(encoding="utf-8")
        output[name] = render_page(source, namespace, slug,
                                   data[namespace][slug], wrapper)
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="Read-only check against committed source-visible HTML")
    args = parser.parse_args()
    try:
        expected = build_pages()
        stale = [name for name, result in expected.items()
                 if (ROOT / name).read_text(encoding="utf-8") != result]
        if args.check:
            if stale:
                print("Stale static Hero art: " + ", ".join(stale), file=sys.stderr)
                return 1
            print("Static Hero art matches reviewed manifest")
            return 0
        for name in stale:
            (ROOT / name).write_text(expected[name], encoding="utf-8")
        print("Validated static Hero art; updated: " + (", ".join(stale) or "none"))
        return 0
    except (ManifestValidationError, OSError, UnicodeError) as exc:
        print("Static Hero generation failed: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
