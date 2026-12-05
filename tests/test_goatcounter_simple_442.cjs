"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");
const source = fs.readFileSync(path.join(__dirname, "../js/goatcounter-simple.js"), "utf8");
const KEY = "ausmalwiese.analytics-consent.v1";

function nodeEl() {
  return { hidden: true, addEventListener(name, fn) { this[name] = fn; } };
}

function mount({choice="", pathname="/", search="", hostname="ausmalwiese.de", protocol="https:",
  referrer="", hash="", skip=false, frame=false, prerender=false, webdriver=false,
  brokenStorage=false, fail=false, missingControl=false}={}) {
  const requests=[];
  const cookieWrites=[];
  const storage=new Map();
  if (choice) storage.set(KEY, choice);
  if (skip) storage.set("skipgc", "t");
  const tag={getAttribute(k){return k === "data-goatcounter-simple" ? "consent" : null;}};
  const panel=nodeEl(), allow=nodeEl(), deny=nodeEl(), settings=nodeEl();
  const page={
    referrer, prerendering:prerender,
    set cookie(value) { cookieWrites.push(value); },
    querySelector(s) {
      return ({
        "script[data-goatcounter-simple]": tag,
        "[data-analytics-consent]": panel,
        "[data-analytics-allow]": allow,
        "[data-analytics-deny]": deny,
        "[data-analytics-settings]": missingControl ? null : settings,
      })[s] || null;
    },
    createElement(){assert.fail("Must not create a remote script or fallback pixel");},
  };
  const origin=protocol + "//" + hostname;
  const location={hostname,pathname,search,origin,protocol,hash};
  const window={
    location, navigator:{webdriver},
    localStorage:{
      getItem(k){if (brokenStorage) throw Error("storage"); return storage.get(k) ?? null;},
      setItem(k,v){if (brokenStorage) throw Error("storage"); storage.set(k,String(v));},
      removeItem(k){storage.delete(k);},
    },
    fetch(url, options){
      requests.push({url:new URL(url), options});
      if (fail) return Promise.reject(Error("network"));
      return Promise.resolve({ok:true});
    },
  };
  window.top=frame ? {} : window;
  vm.runInNewContext(source,{window,document:page,location,URL,URLSearchParams});
  function sent() {
    assert.equal(requests.length,1);
    const {url,options}=requests[0];
    assert.equal(url.origin,origin);
    assert.equal(url.pathname,"/count");
    assert.deepEqual(JSON.parse(JSON.stringify(options)),{
      method:"GET",mode:"same-origin",credentials:"omit",referrerPolicy:"no-referrer",
      cache:"no-store",redirect:"error",keepalive:true,
    });
    assert.ok([...url.searchParams.keys()].every(k=>["p","t","r","q"].includes(k)));
    return Object.fromEntries(url.searchParams);
  }
  return {window,requests,storage,panel,allow,deny,settings,sent,cookieWrites};
}

{
  const x=mount();
  assert.equal(x.requests.length,0);
  assert.equal(x.panel.hidden,false);
  assert.equal(x.settings.hidden,true);
  x.deny.click();
  assert.equal(x.storage.get(KEY),"denied");
  assert.equal(x.requests.length,0);
  x.settings.click();
  assert.equal(x.panel.hidden,false);
  x.allow.click();
  assert.equal(x.sent().p,"/");
  x.deny.click(); x.allow.click();
  x.window.GoatCounterSimple.home();
  assert.equal(x.requests.length,1);
}
{
  const x=mount({choice:"denied"});
  assert.equal(x.requests.length,0);
  assert.equal(x.panel.hidden,true);
}
{
  const x=mount({referrer:"https://example.org/sensitive?token=hello",search:"?secret=private"});
  x.allow.click();
  assert.equal(x.storage.get(KEY),"granted");
  assert.deepEqual(x.sent(),{p:"/",t:"Ausmalwiese",r:"https://example.org"});
  assert.equal(x.window.goatcounter,undefined);
}
{
  const x=mount({choice:"granted",pathname:"/detail.html",search:"?id=1234567&private=redacted",referrer:"https://other.com/foo?email=test"});
  x.window.GoatCounterSimple.detail("bad-id","Ignored");
  assert.equal(x.requests.length,0);
  x.window.GoatCounterSimple.detail("1234567","Hund mit Hut");
  assert.deepEqual(x.sent(),{p:"/ausmalbild/1234567",t:"Hund mit Hut",r:"https://other.com"});
}
{
  const x=mount({choice:"granted",pathname:"/detail.html"});
  x.deny.click();
  x.window.GoatCounterSimple.detail("1234567","Hund");
  assert.equal(x.requests.length,0);
}
{
  const x=mount({choice:"granted",search:"?utm_source=instagram&utm_medium=social&utm_campaign=profile"});
  assert.deepEqual(x.sent(),{p:"/",t:"Ausmalwiese",r:"Instagram profile",q:"?utm_source=instagram&utm_medium=social&utm_campaign=profile"});
}
{
  const x=mount({choice:"granted",search:"?utm_source=instagram&utm_medium=social&utm_campaign=story&utm_campaign=private&token=secret"});
  assert.deepEqual(x.sent(),{p:"/",t:"Ausmalwiese",r:""});
}
for (const [pathname,title] of [["/kita","Kita & Vorschule"],["/kita/herbst","Herbst – 5 Aktivitäten"]]) {
  const x=mount({pathname,search:"?private=redacted"});
  assert.equal(x.requests.length,0);
  x.allow.click();
  assert.deepEqual(x.sent(),{p:pathname,t:title,r:""});
}
{
  const x=mount({choice:"granted",pathname:"/kita/private"});
  x.window.GoatCounterSimple.kita("/kita?private=x");
  assert.equal(x.requests.length,0);
}
for (const options of [{hostname:"preview.ausmalwiese.de"},{protocol:"http:"},
  {frame:true},{prerender:true},{webdriver:true},{skip:true},{brokenStorage:true},{missingControl:true}]) {
  const x=mount({choice:"granted",...options});
  if (options.brokenStorage) x.allow.click();
  assert.equal(x.requests.length,0,JSON.stringify(options));
}
{
  const x=mount({choice:"granted",hash:"#toggle-goatcounter"});
  assert.equal(x.storage.get("skipgc"),"t");
  assert.equal(x.requests.length,0);
  const y=mount({choice:"granted",hash:"#toggle-goatcounter",skip:true});
  assert.equal(y.storage.has("skipgc"),false);
  assert.equal(y.requests.length,0);
}
{
  const x=mount({choice:"granted",fail:true});
  x.window.GoatCounterSimple.home(); x.allow.click();
  assert.equal(x.requests.length,1);
}
// A refusal-only, non-unique preference bridge. Unknown choices and
// existing grants never create a positive permission/tracking cookie.
{
  const x=mount();
  assert.deepEqual(x.cookieWrites,[]);
  x.deny.click();
  assert.deepEqual(x.cookieWrites,["__Host-aw-analytics-optout=1; Path=/; Secure; SameSite=Lax; Max-Age=34560000"]);
  assert.equal(x.requests.length,0);
  x.allow.click();
  assert.equal(x.cookieWrites.at(-1),"__Host-aw-analytics-optout=; Path=/; Secure; SameSite=Lax; Max-Age=0");
}
{
  const x=mount({choice:"denied"});
  assert.equal(x.cookieWrites.length,1);
  assert.match(x.cookieWrites[0],/^__Host-aw-analytics-optout=1;/);
  assert.equal(x.requests.length,0);
}
{
  const x=mount({choice:"granted"});
  assert.deepEqual(x.cookieWrites,[]);
}
{
  const x=mount({choice:"granted",skip:true});
  x.allow.click();
  assert.ok(x.cookieWrites.length > 0);
  assert.ok(x.cookieWrites.every(s=>s.includes("optout=1;")));
  assert.equal(x.requests.length,0);
}
for (const options of [{frame:true},{prerender:true},{hostname:"preview.ausmalwiese.de"},{protocol:"http:"}]) {
  const x=mount({choice:"denied",...options});
  assert.deepEqual(x.cookieWrites,[]);
  assert.equal(x.requests.length,0);
}
{
  const x=mount({brokenStorage:true});
  x.deny.click();
  assert.match(x.cookieWrites[0],/^__Host-aw-analytics-optout=1;/);
  x.allow.click();
  assert.equal(x.cookieWrites.length,1);
  assert.equal(x.requests.length,0);
}
{
  const x=mount({choice:"granted",hash:"#toggle-goatcounter"});
  assert.equal(x.cookieWrites.length,1);
  assert.match(x.cookieWrites[0],/^__Host-aw-analytics-optout=1;/);
}
{
  // Fail closed on old skip-cookie removal until an explicit grant.
  const x=mount({choice:"granted",hash:"#toggle-goatcounter",skip:true});
  assert.equal(x.storage.has("skipgc"),false);
  assert.equal(x.cookieWrites.length,1);
  x.allow.click();
  assert.equal(x.cookieWrites.at(-1),"__Host-aw-analytics-optout=; Path=/; Secure; SameSite=Lax; Max-Age=0");
  assert.equal(x.requests.length,0);
}
console.log("goatcounter-simple #442 first-party consent and opt-out bridge: PASS");
