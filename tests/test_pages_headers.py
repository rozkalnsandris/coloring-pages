"""Contract for the Cloudflare Pages `_headers` payload file.

HTML documents are the version manifest for all content-hash assets.
If a browser may keep an HTML document without revalidating, it keeps
executing the asset chain that document references — including modules
a later deploy has already replaced (the DE/EN basket split survived
two deploys this way). These tests pin the policy: documents always
revalidate, versioned assets stay immutable, registry JSON revalidates.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEADERS_FILE = ROOT / "_headers"


def parse_rules():
    rules = {}
    current = None
    for raw in HEADERS_FILE.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if not raw.startswith((" ", "\t")):
            current = line
            rules[current] = {}
        else:
            key, _, value = line.partition(":")
            rules[current][key.strip().lower()] = value.strip()
    return rules


def test_document_rules_must_revalidate():
    rules = parse_rules()
    for pattern in ("/", "/en/", "/:page", "/en/:page", "/kita/herbst", "/en/preschool/autumn"):
        assert pattern in rules, f"missing document rule {pattern}"
        cc = rules[pattern]["cache-control"]
        assert "max-age=0" in cc or "no-cache" in cc, (pattern, cc)
        assert "must-revalidate" in cc or "no-cache" in cc, (pattern, cc)


def test_no_catch_all_rule():
    # Pages merges Cache-Control from every matching rule; a /* rule
    # would append a second max-age to the immutable asset rules.
    rules = parse_rules()
    assert "/*" not in rules


def test_no_document_rule_allows_positive_browser_ttl():
    rules = parse_rules()
    for pattern, headers in rules.items():
        if pattern.startswith(("/js", "/en/js", "/media", "/assets")):
            continue
        cc = headers.get("cache-control", "")
        assert "immutable" not in cc, (pattern, cc)


def test_versioned_assets_stay_immutable():
    rules = parse_rules()
    for pattern in ("/js/*", "/en/js/*", "/media/*"):
        cc = rules[pattern]["cache-control"]
        assert "max-age=31536000" in cc and "immutable" in cc, (pattern, cc)


def test_registry_json_revalidates():
    rules = parse_rules()
    for name in ("catalog.json", "topics.json", "categories.json", "category-topics.json"):
        cc = rules[f"/{name}"]["cache-control"]
        assert "max-age=0" in cc, (name, cc)
