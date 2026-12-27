"""Instagram /ig + /en/ig Worker routes: server-side landing counts by language."""
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

DE_DEST = "https://ausmalwiese.de/?utm_source=instagram&utm_medium=social&utm_campaign=profile-de"
EN_DEST = "https://ausmalwiese.de/en/?utm_source=instagram&utm_medium=social&utm_campaign=profile-en"


class InstagramIgRouteTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "Node required for Worker runtime simulation")
    def test_ig_redirect_counts_only_eligible_get_requests_by_language(self):
        harness = r"""
const fs=require('fs'),vm=require('vm');
const source=fs.readFileSync('cloudflare/stats-worker.js','utf8').replace('export default {','globalThis.worker = {');
let writes=[];
const env={DB:{prepare(sql){
  if(sql.includes('daily_campaign_events')){
    return {bind(...args){return {run: async()=>{writes.push(args);return {success:true}}}}};
  }
  if(sql.includes('daily_print_qr_scans')){
    const stmt={run: async()=>{return {success:true}}};
    stmt.bind=()=>stmt;
    return stmt;
  }
  throw Error('unexpected SQL '+sql);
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
  let r=await context.worker.fetch(req('https://ausmalwiese.de/ig'),env);
  if(r.status!==302||r.headers.location!=='DE_DEST'||writes.length!==1
     ||writes[0][0]!=='instagram-profile-de'||writes[0][1]!=='landing')throw Error('de GET');
  if(!String(r.headers['cache-control']).includes('no-store'))throw Error('cache');
  r=await context.worker.fetch(req('https://ausmalwiese.de/en/ig'),env);
  if(r.status!==302||r.headers.location!=='EN_DEST'||writes.length!==2
     ||writes[1][0]!=='instagram-profile-en'||writes[1][1]!=='landing')throw Error('en GET');
  r=await context.worker.fetch(req('https://ausmalwiese.de/ig','HEAD'),env);
  if(r.status!==302||writes.length!==2)throw Error('HEAD counted');
  r=await context.worker.fetch(req('https://ausmalwiese.de/en/ig','GET',{'sec-purpose':'prefetch'}),env);
  if(r.status!==302||writes.length!==2)throw Error('prefetch counted');
  r=await context.worker.fetch(req('https://ausmalwiese.de/ig','GET',{},{botManagement:{verifiedBot:true}}),env);
  if(r.status!==302||writes.length!==2)throw Error('verified bot counted');
  r=await context.worker.fetch(req('https://ausmalwiese.de/ig','POST'),env);
  if(r.status!==405||writes.length!==2)throw Error('method');
  r=await context.worker.fetch(req('https://coloring.rozkalns.net/ig'),env);
  if(r.status!==404||writes.length!==2)throw Error('hostname confusion');
  r=await context.worker.fetch(req('https://ausmalwiese.de/ig?next=https://evil.example/'),env);
  if(r.headers.location!=='DE_DEST'||writes.length!==3)throw Error('open redirect');
  env.DB.prepare=()=>{throw Error('D1 unavailable')};
  r=await context.worker.fetch(req('https://ausmalwiese.de/en/ig'),env);
  if(r.status!==302||r.headers.location!=='EN_DEST')throw Error('failure blocked visitor');
  console.log('IG_REDIRECT_SIMULATION=PASS');
}
check().catch(e=>{console.error(e);process.exitCode=1});
""".replace("DE_DEST", DE_DEST).replace("EN_DEST", EN_DEST)
        result = subprocess.run(["node", "-e", harness], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("IG_REDIRECT_SIMULATION=PASS", result.stdout)

    def test_source_markers(self):
        worker = (ROOT / "cloudflare/stats-worker.js").read_text()
        self.assertIn('path === "/ig"', worker)
        self.assertIn('path === "/en/ig"', worker)
        self.assertIn("instagram-profile-de", worker)
        self.assertIn("instagram-profile-en", worker)
        self.assertIn("daily_print_qr_scans_by_lang", worker)
        schema = (ROOT / "cloudflare/stats-schema.sql").read_text()
        self.assertIn("daily_print_qr_scans_by_lang", schema)
        migration = (ROOT / "cloudflare/stats-qr-by-lang-migration.sql").read_text()
        self.assertIn("CREATE TABLE IF NOT EXISTS daily_print_qr_scans_by_lang", migration)


if __name__ == "__main__":
    unittest.main()
