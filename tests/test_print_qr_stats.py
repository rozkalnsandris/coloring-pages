"""Shared printed QR visits: aggregate, host-locked, source-only activation."""
import hashlib
import sqlite3
import json
import shutil
import subprocess
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PrintQrStatsTests(unittest.TestCase):
    def test_static_shared_qr_activated_after_route_and_physical_scan(self):
        svg = ET.fromstring((ROOT / "assets/ausmalwiese-qr-dots.svg").read_text())
        ns = {"s": "http://www.w3.org/2000/svg"}
        self.assertIn("https://ausmalwiese.de/q", svg.findtext("s:title", namespaces=ns))
        self.assertEqual((svg.get("width"), svg.get("height")), ("20mm", "20mm"))
        self.assertEqual(svg.get("viewBox"), "0 0 37 37")
        js = (ROOT / "js/print.js").read_text()
        self.assertIn("PRINT_QR_ROUTE_VERIFIED = true", js)
        asset = (ROOT / "assets/ausmalwiese-qr-dots.svg").read_bytes()
        version = hashlib.sha256(asset).hexdigest()[:16]
        self.assertIn(
            f'const PRINT_QR_ASSET = "assets/ausmalwiese-qr-dots.svg?v={version}"', js
        )
        self.assertIn("buildPrintBrandFooter(qrReady)", js)
        en_svg = ET.fromstring((ROOT / "assets/ausmalwiese-qr-dots-en.svg").read_text())
        self.assertIn("https://ausmalwiese.de/en/q", en_svg.findtext("s:title", namespaces=ns))
        self.assertEqual((en_svg.get("width"), en_svg.get("height")), ("20mm", "20mm"))
        self.assertEqual(en_svg.get("viewBox"), "0 0 37 37")
        self.assertNotIn("ausmalwiese-qr-dots", (ROOT / "tools/coloring-pages-import").read_text())
        self.assertNotIn("assets/ausmalwiese-qr-dots.svg", (ROOT / "js/detail.js").read_text())

    def test_aggregate_schema_and_increments(self):
        with sqlite3.connect(":memory:") as db:
            db.executescript((ROOT / "cloudflare/stats-schema.sql").read_text())
            sql = """INSERT INTO daily_print_qr_scans (day, scan_count)
                     VALUES (date('now'), 1)
                     ON CONFLICT(day) DO UPDATE SET scan_count=scan_count+1"""
            for _ in range(4):
                db.execute(sql)
            self.assertEqual(db.execute("SELECT SUM(scan_count) FROM daily_print_qr_scans").fetchone()[0], 4)
            self.assertEqual([x[1] for x in db.execute("PRAGMA table_info(daily_print_qr_scans)")],
                             ["day", "scan_count"])
            self.assertEqual([x[1] for x in db.execute("PRAGMA table_info(daily_print_qr_scans_by_lang)")],
                             ["day", "lang", "scan_count"])
            by_lang = """INSERT INTO daily_print_qr_scans_by_lang (day, lang, scan_count)
                     VALUES (date('now'), ?, 1)
                     ON CONFLICT(day, lang) DO UPDATE SET scan_count=scan_count+1"""
            for lang in ("de", "de", "en"):
                db.execute(by_lang, (lang,))
            rows = dict(db.execute("SELECT lang, scan_count FROM daily_print_qr_scans_by_lang").fetchall())
            self.assertEqual(rows, {"de": 2, "en": 1})
        worker = (ROOT / "cloudflare/stats-worker.js").read_text()
        self.assertIn("FROM daily_print_qr_scans", worker)
        self.assertIn("qr_scan_count", worker)
        self.assertIn("recent_qr_scans", worker)
        self.assertIn('url.hostname === PRINT_QR_HOST', worker)

    @unittest.skipUnless(shutil.which("node"), "Node required for Worker runtime simulation")
    def test_q_redirect_counts_only_eligible_get_requests(self):
        harness = r"""
const fs=require('fs'),vm=require('vm');
const source=fs.readFileSync('cloudflare/stats-worker.js','utf8').replace('export default {','globalThis.worker = {');
let writes=0;
const env={DB:{prepare(sql){
  if(!sql.includes('daily_print_qr_scans'))throw Error('unexpected SQL');
  const stmt={run: async()=>{writes+=1;return {success:true}}};
  stmt.bind=()=>stmt;
  return stmt;
}}};
class Response {
 constructor(body,opts={}){this.status=opts.status||200;this.headers=opts.headers||{};}
}
const context={Response,URL,TextEncoder,console,crypto:require('node:crypto').webcrypto};
vm.runInNewContext(source,context);
const req=(url,method='GET',headers={},cf={})=>({
 url,method,cf,
 headers:{get:(k)=>headers[k]||null}
});
async function check(){
  let r=await context.worker.fetch(req('https://ausmalwiese.de/q'),env);
  if(r.status!==302||r.headers.location!=='https://ausmalwiese.de/'||writes!==2)throw Error('valid GET');
  if(!String(r.headers['cache-control']).includes('no-store'))throw Error('cache');
  if(r.headers['referrer-policy']!=='no-referrer')throw Error('referrer');
  r=await context.worker.fetch(req('https://ausmalwiese.de/q','HEAD'),env);
  if(r.status!==302||writes!==2)throw Error('HEAD counted');
  r=await context.worker.fetch(req('https://ausmalwiese.de/q','GET',{'sec-purpose':'prefetch'}),env);
  if(r.status!==302||writes!==2)throw Error('prefetch counted');
  r=await context.worker.fetch(req('https://ausmalwiese.de/q','GET',{}, {botManagement:{verifiedBot:true}}),env);
  if(r.status!==302||writes!==2)throw Error('verified bot counted');
  r=await context.worker.fetch(req('https://ausmalwiese.de/q','POST'),env);
  if(r.status!==405||writes!==2)throw Error('method');
  r=await context.worker.fetch(req('https://coloring.rozkalns.net/q'),env);
  if(r.status!==404||writes!==2)throw Error('hostname confusion');
  r=await context.worker.fetch(req('https://ausmalwiese.de/q?next=https://evil.example/'),env);
  if(r.headers.location!=='https://ausmalwiese.de/'||writes!==4)throw Error('open redirect');
  r=await context.worker.fetch(req('https://ausmalwiese.de/en/q'),env);
  if(r.status!==302||r.headers.location!=='https://ausmalwiese.de/en/'||writes!==6)throw Error('english GET');
  r=await context.worker.fetch(req('https://ausmalwiese.de/en/q','HEAD'),env);
  if(r.status!==302||r.headers.location!=='https://ausmalwiese.de/en/'||writes!==6)throw Error('english HEAD counted');
  r=await context.worker.fetch(req('https://coloring.rozkalns.net/en/q'),env);
  if(r.status!==404||writes!==6)throw Error('english hostname confusion');
  env.DB.prepare=()=>({run:async()=>{throw Error('D1 unavailable')}});
  r=await context.worker.fetch(req('https://ausmalwiese.de/q'),env);
  if(r.status!==302)throw Error('failure blocked visitor');
  console.log('QR_REDIRECT_SIMULATION=PASS');
}
check().catch(e=>{console.error(e);process.exitCode=1});
"""
        result = subprocess.run(["node", "-e", harness], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("QR_REDIRECT_SIMULATION=PASS", result.stdout)

    def test_qr_totals_remain_available_in_worker_but_not_engagement_ui(self):
        worker = (ROOT / "cloudflare/stats-worker.js").read_text()
        admin = (ROOT / "js/stats-admin.js").read_text()
        stats = (ROOT / "stats.html").read_text()
        traffic = (ROOT / "traffic.html").read_text()
        traffic_admin = (ROOT / "js/traffic-admin.js").read_text()

        self.assertIn("qr_scan_count", worker)
        self.assertIn("recent_qr_scans", worker)
        self.assertIn("FROM daily_print_qr_scans", worker)
        self.assertNotIn("qr_scan_count", admin)
        self.assertNotIn("recent_qr_scans", admin)
        self.assertNotIn("data-stats-qr-total", stats)
        self.assertNotIn("data-stats-qr-recent", stats)
        self.assertNotIn("data-traffic-qr", traffic)
        self.assertNotIn("getOverview(", traffic_admin)
        self.assertNotIn("getCampaigns(", traffic_admin)
        self.assertIn("noindex,nofollow,noarchive", stats)


if __name__ == "__main__":
    unittest.main()
