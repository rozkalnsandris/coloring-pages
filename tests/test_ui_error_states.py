"""Dependency-free Node UI regression checks and a conservative SEO preflight."""

import hashlib
import json
import shutil
import subprocess
import unittest
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def node_check(source, fixture):
    if not shutil.which("node"):
        raise unittest.SkipTest("Node is needed for dependency-free UI behavior tests")
    result = subprocess.run(
        ["node", "-e", source, json.dumps(fixture)],
        cwd=ROOT, capture_output=True, text=True, check=True,
    )
    return json.loads(result.stdout)


HOME_HARNESS = r"""
const vm = require('node:vm');
const fs = require('node:fs');
const f = JSON.parse(process.argv[1]);
const empty = {hidden: true, textContent: 'Keine passenden Malvorlagen gefunden.'};
const count = {textContent: ''};
const total = {textContent: ''};
const gallery = {cards: [{demo:true}], replaceChildren(...nodes) {
  this.cards = nodes.flatMap(n => n.children || [n]);
}};
const selectors = {
  '[data-gallery]':gallery, '[data-empty-state]':empty,
  '[data-result-count]':count, '[data-total-count]':total,
};
const document = {
  querySelector:s => selectors[s] || null,
  querySelectorAll:() => [],
  createDocumentFragment:() => ({children:[], append(v){this.children.push(v)}}),
  createElement:tag => ({
    tag, dataset:{}, children:[],
    append(...items){this.children.push(...items)},
    setAttribute(){}, classList:{add(){}, remove(){}, toggle(){}},
  }),
};
const location = {search:''};
const window = {location:{hash:''}, addEventListener(){}};
const ctx = {window, document, location, URLSearchParams, Intl,
  fetch: async (url) => {
    if (url === '/categories.json') return {ok:true,json:async()=>({
      schema:"rozkalns.coloring-pages.categories.v2", revision:1, categories:[
        {id:"tiere",label:"Tiere"},{id:"fahrzeuge",label:"Fahrzeuge"},
        {id:"alphabet",label:"Alphabet"},{id:"lernen",label:"Lernen"},
        {id:"figuren",label:"Figuren & Helden"},{id:"jahreszeiten",label:"Jahreszeiten & Feste"}
      ]})};
    if (url === '/topics.json') return {ok:true,json:async()=>({schema:"rozkalns.coloring-pages.topics.v2",revision:1,topics:[{id:"winter",label:"Winter",icon:"❄️",kind:"seasonal",active_from:"12-01",active_to:"02-29",legacy_terms:[]}]})};
    if (f.mode === 'network') throw new Error('offline');
    return {ok:f.mode !== 'http', json: async () => f.catalog};
  },
};
vm.runInNewContext(fs.readFileSync('js/app.js','utf8'),ctx);
setImmediate(() => console.log(JSON.stringify({
  cards:gallery.cards.map(c => ({demo:!!c.demo, title:c.dataset?.title || ''})),
  message:empty.textContent, hidden:empty.hidden,
  count:count.textContent, total:total.textContent,
})));
"""


LIKE_HARNESS = r"""
const vm = require('node:vm');
const fs = require('node:fs');
const f = JSON.parse(process.argv[1]);
const handlers = {};
const attrs = {};
const likeStatus = {textContent:'', hidden:true};
const likeRetryWrap = {hidden:true};
const likeRetryButton = {
  disabled:true,
  addEventListener(name,cb){handlers.retry=cb},
};
const likeLabel = {textContent:''};
const likeCount = {textContent:'0'};
const heart = {textContent:'♡'};
const likeButton = {
  disabled:false, classList:{toggle(){},remove(){}},
  setAttribute(name,value){attrs[name]=value},
  querySelector:() => heart,
  addEventListener(name,cb){handlers[name]=cb},
};
let getCalls=0, likeCalls=0;
const window = {ColoringStats:{
  getPage: async () => {
    getCalls++;
    if (getCalls <= (f.initialFailures || 0)) throw new Error('status api unavailable');
    return {liked:true,like_count:4};
  },
  addLike: async () => {
    likeCalls++;
    if (f.fail) throw new Error('api unavailable');
    return {reacted:true,like_count:1};
  },
}};
const code = fs.readFileSync('js/detail.js','utf8');
const section = code.slice(code.indexOf('function renderLikeState('),
                           code.indexOf('async function loadDetail()'));
const snapshot = () => ({
  disabled:likeButton.disabled, text:likeStatus.textContent,
  hidden:likeStatus.hidden, pressed:attrs['aria-pressed'],
  retryHidden:likeRetryWrap.hidden, retryDisabled:likeRetryButton.disabled,
  count:likeCount.textContent,
});
const context = {
  likeStatus, likeRetryWrap, likeRetryButton, likeButton,
  likeLabel, likeCount, window, handlers,
};
vm.runInNewContext('let loadedEntryId="sample";\n'+section+
                   '\nglobalThis.runHydrate = hydrateLikeState;', context);
if (f.init) {
  Promise.resolve(context.runHydrate("sample")).then(async () => {
    const initial=snapshot();
    await handlers.retry();
    console.log(JSON.stringify({initial, afterRetry:snapshot(), getCalls, likeCalls}));
  });
} else {
  (async () => {
    const pending=handlers.click();
    await handlers.click();
    await pending;
    await handlers.click();
    await context.runHydrate("sample");
    console.log(JSON.stringify({...snapshot(), likeCalls, getCalls}));
  })();
}
"""


DETAIL_SEO_HARNESS = r"""
const fs = require('node:fs');
const vm = require('node:vm');
const fixture = JSON.parse(process.argv[1]);
const tags = [];
let fetchCalls = 0;
const status = {textContent: ''};
const description = {
  content: 'Malvorlage für Kinder, optimiert für A4.',
  setAttribute(name, value) { if (name === 'content') this.content = value; },
};
const document = {
  head: {append: tag => tags.push(tag)},
  createElement: tag => ({
    tagName: tag, attributes: {},
    setAttribute(name, value) { this.attributes[name] = value; },
  }),
  querySelector: selector => {
    if (selector === 'meta[name="description"]') return description;
    if (selector === 'meta[name="robots"]') {
      return tags.find(tag => tag.tagName === 'meta' && tag.attributes.name === 'robots') || null;
    }
    if (selector === '[data-detail-status]') return status;
    if (selector === 'link[rel="canonical"]') {
      return tags.find(tag => tag.tagName === 'link' && tag.attributes.rel === 'canonical') || null;
    }
    return null;
  },
};
const ctx = {
  document, URLSearchParams,
  window: {location: {search: fixture.search}, ColoringStats: {}},
  detailRoot: null, detailTitle: {textContent: ''},
  detailDescription: {textContent: ''},
  detailCategory: null, detailTopicNav: null, detailTopicLinks: null, detailTopicBadges: null,
  detailCharacter: null, detailAge: null,
  detailDifficulty: null, detailPagesBadge: null,
  printLink: null, printLabel: null,
  entryPages: entry => entry.pages || [{preview:'/preview.webp', print:'/print.png'}],
  DETAIL_CATEGORY_LABELS: {}, DETAIL_DIFFICULTY_LABELS: {},
  renderPageSwitcher() {}, selectPage() {}, setAction() {},
  loadDetailTopicRegistry: async () => new Map(), renderDetailTopics() {},
  hydrateLikeState: async () => {},
  fetch: async () => {
    fetchCalls++;
    if (fixture.mode === 'network') throw Error('temporary network failure');
    if (fixture.mode === 'http') return {ok:false};
    return {ok:true, json: async () => fixture.catalog};
  },
};
const source = fs.readFileSync('js/detail.js', 'utf8');
const start = source.indexOf('function markMissingDetailNoindex()');
const end = source.indexOf('\nloadDetail();', start);
if (start < 0 || end < 0) throw Error('detail SEO segment absent');
vm.runInNewContext('let loadedEntryId = "";\n' + source.slice(start, end), ctx);
ctx.loadDetail().then(() => fixture.repeat ? ctx.loadDetail() : null)
  .then(() => console.log(JSON.stringify({
  robots: tags.filter(tag => tag.tagName === 'meta').map(tag => tag.attributes),
  canonicals: tags.filter(tag => tag.tagName === 'link' && tag.attributes.rel === 'canonical')
                  .map(tag => tag.attributes.href),
  title: ctx.detailTitle.textContent,
  message: ctx.detailDescription.textContent,
  status: status.textContent,
  fetchCalls,
  description: description.content,
})));
"""


class UIErrorStateTests(unittest.TestCase):
    def test_only_missing_or_confirmed_absent_detail_ids_get_noindex(self):
        known = {"id":"1234567","title":"Dino","preview":"/p.webp",
                 "print":"/p.png","category":"tiere",
                 "difficulty":"easy","age":"3-6"}
        cases = [
            ("confirmed-missing", "?id=7654321", "ok", [known], True),
            ("valid", "?id=1234567", "ok", [known], False),
            ("missing-id", "", "ok", [known], True),
            ("empty-id", "?id=", "ok", [known], True),
            ("missing-id-with-page", "?page=2", "network", [known], True),
            ("network-failure", "?id=7654321", "network", [known], False),
            ("http-failure", "?id=7654321", "http", [known], False),
            ("invalid-catalog", "?id=7654321", "ok", {"error":"bad"}, False),
        ]
        for label, query, mode, catalog, expected_noindex in cases:
            with self.subTest(case=label):
                state = node_check(DETAIL_SEO_HARNESS, {
                    "search": query, "mode": mode, "catalog": catalog})
                self.assertEqual(
                    state["robots"],
                    [{"name": "robots", "content": "noindex"}]
                    if expected_noindex else [])
                if expected_noindex:
                    self.assertIn("nicht verfügbar", state["title"])
                    self.assertTrue(state["message"])
                    self.assertEqual(state["status"], state["message"])
                if label in ("missing-id", "empty-id", "missing-id-with-page"):
                    self.assertEqual(state["fetchCalls"], 0)
                    self.assertEqual(state["canonicals"], [])
                else:
                    self.assertEqual(state["fetchCalls"], 1)
                if label == "valid":
                    self.assertEqual(state["title"], "Dino")

    def test_only_verified_detail_ids_receive_one_canonical(self):
        entry = {"id":"1234567","title":"Dino","category":"tiere",
                 "difficulty":"easy","age":"3-6"}
        cases = [
            ("valid-with-campaign", "?id=1234567&campaign=school", "ok",
             [entry], ["https://ausmalwiese.de/detail.html?id=1234567"], True),
            ("unknown-id", "?id=7654321", "ok", [entry], [], False),
            ("no-id", "", "ok", [entry], [], True),
            ("empty-id", "?id=", "ok", [entry], [], True),
            ("network", "?id=1234567", "network", [entry], [], False),
            ("http-failure", "?id=1234567", "http", [entry], [], False),
            ("invalid-catalog", "?id=1234567", "ok", {"bad":True}, [], False),
            ("unrenderable", "?id=1234567", "ok", [{**entry,"pages":[]}], [], False),
        ]
        for label, query, mode, catalog, expected, repeat in cases:
            with self.subTest(case=label):
                result = node_check(DETAIL_SEO_HARNESS, {
                    "search":query,"mode":mode,"catalog":catalog,"repeat":repeat})
                self.assertEqual(result["canonicals"], expected)
                self.assertEqual(len(result["canonicals"]),
                                 len(set(result["canonicals"])))
                if label in ("unknown-id", "no-id", "empty-id"):
                    self.assertEqual(result["robots"],
                                     [{"name":"robots","content":"noindex"}])
                else:
                    self.assertEqual(result["robots"], [])

    def test_catalog_verified_detail_meta_descriptions(self):
        original = "Malvorlage für Kinder, optimiert für A4."
        one_page = {"id":"1234567","title":"Dino","category":"tiere",
                    "difficulty":"easy","age":"3-6"}
        two_page = {**one_page, "id":"7654321", "title":"Kürbis",
                    "pages":[{"preview":"/one.webp","print":"/one.png"},
                             {"preview":"/two.webp","print":"/two.png"}]}
        for label, query, catalog, want in (
            ("one-page", "?id=1234567", [one_page],
             "Dino – kostenlose A4-Malvorlage für Kinder. "
             "Als PNG herunterladen oder direkt ausdrucken."),
            ("two-page", "?id=7654321", [two_page],
             "Kürbis – kostenlose Malaktivität mit 2 A4-Seiten für Kinder. "
             "Als PNG herunterladen oder direkt ausdrucken."),
        ):
            with self.subTest(case=label):
                state = node_check(DETAIL_SEO_HARNESS, {
                    "search":query,"mode":"ok","catalog":catalog})
                self.assertEqual(state["description"], want)
                self.assertEqual(state["canonicals"],
                                 ["https://ausmalwiese.de/detail.html" + query])
                self.assertEqual(state["robots"], [])
                self.assertNotEqual(state["description"], original)

        for label, query, mode, catalog in (
            ("missing", "?id=9999999", "ok", [one_page]),
            ("offline", "?id=1234567", "network", [one_page]),
            ("http-error", "?id=1234567", "http", [one_page]),
            ("invalid-catalog", "?id=1234567", "ok", {"error":"invalid"}),
            ("no-id", "", "ok", [one_page]),
        ):
            with self.subTest(case=label):
                state = node_check(DETAIL_SEO_HARNESS, {
                    "search":query,"mode":mode,"catalog":catalog})
                self.assertEqual(state["description"], original)

    def test_catalog_http_network_and_invalid_json_are_not_demo_cards(self):
        for mode, catalog in [
            ("http", []), ("network", []), ("ok", {"error":"bad"})
        ]:
            with self.subTest(mode=mode):
                state = node_check(HOME_HARNESS, {"mode":mode,"catalog":catalog})
                self.assertEqual(state["cards"], [])
                self.assertFalse(state["hidden"])
                self.assertIn("konnten nicht geladen", state["message"])
                self.assertEqual(state["total"], "0")

    def test_empty_catalog_and_published_catalog(self):
        empty = node_check(HOME_HARNESS, {"mode":"ok","catalog":[]})
        self.assertEqual(empty["cards"], [])
        self.assertIn("keine Malvorlagen verfügbar", empty["message"])
        loaded = node_check(HOME_HARNESS, {"mode":"ok","catalog":[
            {"id":"1234567","title":"Dino","thumb":"/media/dino.webp",
             "age":"3-6","difficulty":"easy","category":"tiere"}
        ]})
        self.assertEqual(loaded["cards"], [{"demo":False,"title":"Dino"}])
        self.assertTrue(loaded["hidden"])
        self.assertEqual(loaded["total"], "1")

    def test_like_initial_read_error_offers_safe_retry(self):
        result = node_check(LIKE_HARNESS, {"init":True, "initialFailures":1})
        failed = result["initial"]
        self.assertTrue(failed["disabled"])
        self.assertFalse(failed["hidden"])
        self.assertIn("nicht verfügbar", failed["text"])
        self.assertFalse(failed["retryHidden"])
        self.assertFalse(failed["retryDisabled"])
        restored = result["afterRetry"]
        self.assertFalse(restored["disabled"])
        self.assertTrue(restored["hidden"])
        self.assertTrue(restored["retryHidden"])
        self.assertEqual(restored["pressed"], "false")
        self.assertEqual(restored["count"], "4")
        self.assertEqual(result["getCalls"], 2)
        self.assertEqual(result["likeCalls"], 0)

    def test_like_retry_can_fail_again_without_enabling_unknown_state(self):
        result = node_check(LIKE_HARNESS, {"init":True, "initialFailures":2})
        self.assertTrue(result["afterRetry"]["disabled"])
        self.assertFalse(result["afterRetry"]["retryHidden"])
        self.assertFalse(result["afterRetry"]["retryDisabled"])
        self.assertEqual(result["likeCalls"], 0)

    def test_like_success_and_uncertainty_both_prevent_resubmission(self):
        failed = node_check(LIKE_HARNESS, {"fail":True})
        self.assertTrue(failed["disabled"])
        self.assertFalse(failed["hidden"])
        self.assertIn("nicht bestätigt", failed["text"])
        good = node_check(LIKE_HARNESS, {"fail":False})
        self.assertTrue(good["disabled"])
        self.assertTrue(good["hidden"])
        self.assertEqual(good["pressed"], "true")
        self.assertEqual(good["likeCalls"], 1)
        self.assertEqual(failed["likeCalls"], 1)
        self.assertEqual(good["getCalls"], 0)
        self.assertEqual(failed["getCalls"], 0)
        self.assertEqual(failed["count"], "0")


class PageHead(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title = False
        self.description = False
        self.robots = ""
        self.canonicals = []

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == "title":
            self.title = True
        if tag == "meta":
            if attrs.get("name") == "description" and attrs.get("content"):
                self.description = True
            if attrs.get("name") == "robots":
                self.robots = attrs.get("content", "")
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonicals.append(attrs.get("href"))


class SEOPreflightTests(unittest.TestCase):
    def test_verified_home_kita_canonicals_and_admin_noindex(self):
        verified = {
            "index.html": "https://ausmalwiese.de/",
            "kita.html": "https://ausmalwiese.de/kita",
        }
        for page, expected in verified.items():
            parser = PageHead()
            parser.feed((ROOT / page).read_text(encoding="utf-8"))
            self.assertTrue(parser.title, page)
            self.assertTrue(parser.description, page)
            self.assertEqual(parser.canonicals, [expected], page)
            self.assertNotIn("?", parser.canonicals[0],
                             "Campaign parameters must not enter the canonical")

        # The detail shell serves many distinct IDs. A generic canonical
        # here would collapse every individual coloring page to one URL.
        detail = PageHead()
        detail.feed((ROOT / "detail.html").read_text(encoding="utf-8"))
        self.assertTrue(detail.title)
        self.assertTrue(detail.description)
        self.assertEqual(detail.canonicals, [])
        self.assertEqual(detail.robots, "")

        for page in ("stats.html", "traffic.html"):
            parser = PageHead()
            parser.feed((ROOT / page).read_text(encoding="utf-8"))
            self.assertIn("noindex", parser.robots)

    def test_sitemap_lists_only_verified_public_canonicals(self):
        docker = (ROOT / "Dockerfile").read_text(encoding="utf-8")
        self.assertIn("COPY robots.txt sitemap.xml /usr/share/nginx/html/", docker)

        sitemap = ET.parse(ROOT / "sitemap.xml").getroot()
        namespace = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        self.assertEqual(sitemap.tag, "{http://www.sitemaps.org/schemas/sitemap/0.9}urlset")
        urls = [element.text for element in sitemap.findall("sm:url/sm:loc", namespace)]
        self.assertEqual(urls, [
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
        ])
        self.assertEqual(len(urls), len(set(urls)), "Duplicate URLs in sitemap")
        self.assertFalse(any("?" in item or "detail.html" in item for item in urls))
        self.assertFalse(any("stats.html" in item or "traffic.html" in item for item in urls))
        self.assertFalse(sitemap.findall(".//sm:lastmod", namespace),
                         "Do not invent update timestamps")

        robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
        self.assertEqual(robots.splitlines(), [
            "User-agent: *",
            "Allow: /",
            "",
            "Sitemap: https://ausmalwiese.de/sitemap.xml",
        ])
        self.assertNotIn("Disallow:", robots,
                         "Keep existing admin noindex crawlable")
        doc = (ROOT / "docs/SEO_PREFLIGHT_V1.md").read_text(encoding="utf-8")
        self.assertIn("fresh LIVE IDs", doc)
        self.assertIn("HTTP 200", doc)
        self.assertIn("Cloudflare Access", doc)

    def test_error_status_is_in_initial_markup_and_versions_match(self):
        index = (ROOT / "index.html").read_text(encoding="utf-8")
        detail = (ROOT / "detail.html").read_text(encoding="utf-8")
        self.assertIn('data-empty-state role="status" aria-live="polite"', index)
        self.assertIn('data-like-status role="status" aria-live="polite"', detail)
        for filename, pages in (
            ("js/app.js", ("index.html","detail.html","kita.html")),
            ("js/detail.js", ("detail.html",)),
        ):
            version = hashlib.sha256((ROOT / filename).read_bytes()).hexdigest()[:16]
            for page in pages:
                html = (ROOT / page).read_text(encoding="utf-8")
                self.assertIn(filename+"?v="+version, html, page)


if __name__ == "__main__":
    unittest.main()
