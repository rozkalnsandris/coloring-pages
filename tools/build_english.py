"""Build the same static site in English in the image staging directory."""
import hashlib
import html
import json
import re
import sys
from pathlib import Path

ORIGIN = "https://ausmalwiese.de"
PAGES = {
    "index": "/", "detail": "/detail.html", "print": "/print.html",
    "tiere": "/tiere", "fahrzeuge": "/fahrzeuge", "figuren": "/figuren",
    "alphabet": "/alphabet", "lernen": "/lernen", "essen-natur": "/essen-natur",
    "jahreszeiten": "/jahreszeiten", "herbst": "/herbst", "halloween": "/halloween",
    "weihnachten": "/weihnachten", "winter": "/winter", "advent": "/advent", "sommer": "/sommer", "fruehling": "/fruehling", "ostern": "/ostern", "blumen": "/blumen", "sport": "/sport", "einhoerner": "/einhoerner", "dinosaurier": "/dinosaurier", "bauernhof": "/bauernhof", "obst": "/obst", "gemuese": "/gemuese", "meerestiere": "/meerestiere", "weltraum": "/weltraum", "zahlen-lernen": "/zahlen-lernen", "wildtiere": "/wildtiere", "buchstaben": "/buchstaben", "sankt-martin": "/sankt-martin", "menschen": "/menschen", "blockwelt": "/blockwelt", "haustiere": "/haustiere", "berufe": "/berufe", "ausschneiden": "/ausschneiden", "tanzen": "/tanzen", "autos": "/autos", "drachen": "/drachen", "baufahrzeuge": "/baufahrzeuge", "deutschland": "/deutschland", "babys": "/babys", "maerchen": "/maerchen", "wetter": "/wetter", "einsatzfahrzeuge": "/einsatzfahrzeuge", "verkehrsmittel": "/verkehrsmittel", "nikolaus": "/nikolaus", "kuchen-suesses": "/kuchen-suesses", "lesen": "/lesen", "schulanfang": "/schulanfang",
    "kita": "/kita",
    "kita-herbst": "/kita/herbst", "kita-winter": "/kita/winter", "kalender": "/kalender.html",
    "datenschutz": "/datenschutz.html", "impressum": "/impressum.html",
}
COPY = json.loads(Path(__file__).with_name("en.json").read_text(encoding="utf-8"))


def _load_en_paths():
    # The sitemap generator owns the route table; its EN_PATHS mapping is the
    # single source of truth for English public paths (domain-independent:
    # only the path below /en changes, never the origin).
    import importlib.machinery
    import importlib.util
    source = Path(__file__).with_name("coloring-pages-sitemap")
    loader = importlib.machinery.SourceFileLoader("coloring_pages_sitemap", str(source))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module.EN_PATHS


EN_PATHS = _load_en_paths()


def en_url_path(path):
    """Public English URL path (with the /en prefix) for a German page path."""
    return "/en" + EN_PATHS.get(path, path)


EN_PAGES = {name: en_url_path(path) for name, path in PAGES.items()}
# Only these clients consume the public registries/catalogue. Analytics, aliases
# and reports keep their original response handling and endpoints.
READERS = {
    "app.js", "category.js", "detail.js", "print.js", "calendar.js",
    "kita.js", "kita-package.mjs", "topic-landing.js", "print-basket-ui.mjs",
    "print-basket-print-session.mjs", "book-output-session.mjs",
}


def translate(value):
    key = " ".join(html.unescape(value).split())
    if key not in COPY:
        return value
    return value.replace(value.strip(), html.escape(COPY[key], quote=True))


def english_html(source, path, en_path):
    source = source.replace('lang="de"', 'lang="en"')
    # The home title is styled one letter at a time.
    for word in ("Entdecker", "Kinder"):
        def spans(text):
            return "".join(f"<span>{c}</span>" for c in text)
        source = source.replace(spans(word), spans(COPY[word]))
    # No static DE thumbnails before the localized catalogue is resolved.
    source = re.sub(r'<article class="coloring-card">(?:(?!</article>).)*?/media/.*?</article>',
                    "", source, flags=re.S)
    source = re.sub(r'(<span data-(?:category|topic)-total>)\d+', r'\g<1>0', source)
    source = re.sub(r'>([^<>]+)<', lambda m: ">" + translate(m[1]) + "<", source)
    source = re.sub(
        r'((?:alt|aria-label|title|placeholder|content|data-category-label|data-topic-label|data-title)=")([^"]*)"',
        lambda m: m[1] + translate(m[2]) + '"', source)
    source = re.sub(r'(src|href)="(assets|css)/', r'\1="/\2/', source)
    # The homepage hero has a language-specific variant (signpost wording).
    if en_path in ("/en/", "/en/index.html"):
        source = source.replace("/assets/hero-illustration.webp",
                                "/assets/hero-illustration-en.webp")
    source = re.sub(r'(src|href)="/?js/', r'\1="/en/js/', source)
    source = re.sub(r'(<a\b[^>]*\bhref=")/(?!(?:media|assets)/|/)', r'\1/en/', source)
    source = source.replace(f'href="{ORIGIN}{path}"', f'href="{ORIGIN}{en_path}"')
    # Open Graph URLs live in content=, not href=; point og:url at /en.
    source = source.replace(f'content="{ORIGIN}{path}"', f'content="{ORIGIN}{en_path}"')
    # The homepage WebSite JSON-LD describes the English site on /en/.
    source = source.replace('"url": "https://ausmalwiese.de/"',
                            '"url": "https://ausmalwiese.de/en/"')
    source = source.replace('"inLanguage": "de-DE"', '"inLanguage": "en"')
    # BreadcrumbList JSON-LD: localize item URLs and names like the visible
    # breadcrumb navigation; the text-node pass cannot see inside JSON.
    source = re.sub(r'("item":\s*")' + re.escape(ORIGIN) + r'(?=/|")',
                    r'\g<1>' + ORIGIN + '/en', source)
    source = re.sub(r'("name":\s*")([^"]+)(")',
                    lambda m: m[1] + COPY.get(
                        " ".join(html.unescape(m[2]).split()), m[2]) + m[3],
                    source)
    if 'rel="canonical"' not in source and path not in ("/detail.html", "/print.html"):
        source = source.replace("</head>", f'  <link rel="canonical" href="{ORIGIN}{en_path}">\n</head>')
    # Links to other pages were prefixed with /en above (and in JSON-LD);
    # translate the German slug of every mapped route to its English path,
    # longest first so /kita/herbst wins over /kita.
    for de_path, slug in sorted(EN_PATHS.items(), key=lambda item: -len(item[0])):
        if de_path == slug:
            continue
        source = source.replace(f'href="/en{de_path}"', f'href="/en{slug}"')
        source = source.replace(f'href="/en{de_path}/"', f'href="/en{slug}/"')
        source = source.replace(f'"{ORIGIN}/en{de_path}"', f'"{ORIGIN}/en{slug}"')
    return source


# Scripts injected into every page head by controls(). nginx serves /js with
# Cache-Control max-age=14400, so an unversioned URL keeps the old file in
# browser caches for up to 4 hours after a deploy. english-titles.js changes
# with content publishes (new English titles), which made the EN calendar
# serve stale titles after the 2026-12-23 titles deploy. Give every injected
# script the same ?v=<content hash> treatment the static pages already use
# for favicon/app.css, computed from the file so it can never go stale.
VERSIONED_ASSETS = ("js/language.js", "js/activity-media.js",
                    "js/english-titles.js", "js/english.js")


def asset_versions(root):
    return {name: hashlib.sha256((root / name).read_bytes()).hexdigest()[:16]
            for name in VERSIONED_ASSETS}


def controls(source, path, en_path, english, versions):
    code, label, href = ("de", "Deutsch", path) if english else ("en", "English", en_path)
    marker = '<div class="print-toolbar">' if path == "/print.html" else '<div class="header-actions">'
    if source.count(marker) != 1:
        raise ValueError(f"Missing language switch location for {path}")
    anchor = (f'<a class="language-link" data-language-link lang="{code}" hreflang="{code}" '
              f'href="{href}" aria-label="{label}" title="{label}">{code.upper()}</a>')
    head = ['<link rel="stylesheet" href="/css/language.css">',
            f'<script src="/js/language.js?v={versions["js/language.js"]}" defer></script>']
    if english or path == "/detail.html":
        # A reader can call AusmalEnglish.read as soon as its catalogue fetch
        # resolves, which may beat a later deferred script on a slow phone.
        # Keep activity-media ahead of english.js, moving the page's own copy
        # (detail/print) instead of loading it twice.
        source = re.sub(r'\s*<script src="[^"]*js/activity-media\.js[^"]*" defer></script>',
                        "", source)
        head.append(f'<script src="/js/activity-media.js?v={versions["js/activity-media.js"]}" defer></script>')
        head.append(f'<script src="/js/english-titles.js?v={versions["js/english-titles.js"]}" defer></script>')
        head.append(f'<script src="/js/english.js?v={versions["js/english.js"]}" defer></script>')
    if path not in ("/detail.html", "/print.html"):
        head.extend([f'<link rel="alternate" hreflang="de" href="{ORIGIN}{path}">',
                     f'<link rel="alternate" hreflang="en" href="{ORIGIN}{en_path}">',
                     f'<link rel="alternate" hreflang="x-default" href="{ORIGIN}{path}">'])
    # Deferred scripts run in document order. The calendar loads its reader
    # from the head, so the language scripts must precede any head script,
    # not just sit before </head> after it.
    first_head_script = re.search(r"<script\b", source[:source.index("</head>")])
    if first_head_script:
        block = "\n  ".join(head) + "\n  "
        source = source[:first_head_script.start()] + block + source[first_head_script.start():]
    else:
        source = source.replace("</head>", "  " + "\n  ".join(head) + "\n</head>", 1)
    return source.replace(marker, marker + "\n        " + anchor)


def english_js(name, source):
    # Match complete quoted UI strings, never substrings of identifiers,
    # user data or API keys. Handle the escaped generated hero manifest too.
    for key, value in COPY.items():
        if key in source:
            source = source.replace(json.dumps(key, ensure_ascii=False), json.dumps(value, ensure_ascii=False))
            source = source.replace('`' + key + '`', '`' + value + '`')
        if name == "topic-hero-content.js":
            source = source.replace(json.dumps(key), json.dumps(value))
    if name in READERS:
        source = source.replace('fetch("catalog.json"', 'fetch("/catalog.json"')
        source = re.sub(r'await (response|catalogResponse|topicsResponse)\.json\(\)',
                        r'await AusmalEnglish.read(\1)', source)
        if 'AusmalEnglish.read(' not in source or '.json()' in source:
            raise ValueError(f"Check catalogue reader in {name}")
    if name in ("app.js", "detail.js", "category.js", "topic-landing.js",
                "category-topic-discovery.js", "kita.js", "print-basket-ui.mjs"):
        for route in [*PAGES.values(), "/#hero", "/index.html"]:
            if route != "/" or name == "topic-landing.js":
                source = source.replace(f'"{route}"', f'"{en_url_path(route)}"')
        source = source.replace("/detail?id=", "/en/detail?id=")
        # Cards rendered on a nested preschool page also need a rooted link.
        source = source.replace('`detail?', '`/en/detail?')
    if name in ("app.js", "category.js", "calendar.js"):
        # Keep the original topic membership even when the displayed title changes.
        topic_text = ('String(entry.title || "") + " " + String(entry.character || "")'
                      if name == "calendar.js" else '`${entry?.title || ""} ${entry?.character || ""}`')
        if source.count(topic_text) != 1:
            raise ValueError(f"Check legacy topic matching in {name}")
        source = source.replace(topic_text, "entry.legacyTopicText")
    if name == "detail.js":
        source = source.replace('DETAIL_CATEGORY_LABELS[entry.category] || entry.category',
                                'AusmalEnglish.categoryLabel(entry.category)')
    if name == "print.js":
        source = source.replace('"assets/', '"/assets/').replace(">Noch mehr Ausmalbilder?<", ">More coloring pages?<")
        source = source.replace(">ausmalwiese.de<", ">ausmalwiese.de/en/<")
    return source


def en_file_name(en_path):
    """Staged file name for an English URL path (/en/jobs -> jobs.html)."""
    rel = en_path[len("/en"):].lstrip("/")
    if not rel:
        return "index.html"
    return rel if rel.endswith(".html") else rel + ".html"


def build(root):
    versions = asset_versions(root)
    target = root / "en"
    (target / "js").mkdir(parents=True)
    for name, path in PAGES.items():
        page = root / (name + ".html")
        source = page.read_text(encoding="utf-8")
        en_path = EN_PAGES[name]
        target_file = target / en_file_name(en_path)
        target_file.parent.mkdir(parents=True, exist_ok=True)
        target_file.write_text(controls(english_html(source, path, en_path), path, en_path, True, versions), encoding="utf-8")
        page.write_text(controls(source, path, en_path, False, versions), encoding="utf-8")
    for script in (root / "js").glob("*.*js"):
        if script.name.endswith("-admin.js") or script.name in {"english.js", "english-titles.js", "language.js"}:
            continue
        result = english_js(script.name, script.read_text(encoding="utf-8"))
        (target / "js" / script.name).write_text(result, encoding="utf-8")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
