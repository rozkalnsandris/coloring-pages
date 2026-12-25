/* GoatCounter SIMPLE #442: consent-gated, minimized first-party transport. */
(() => {
  "use strict";

  const tag = document.querySelector("script[data-goatcounter-simple]");
  const consentMode = tag?.getAttribute("data-goatcounter-simple") === "consent";
  if (!consentMode || location.protocol !== "https:"
      || !["ausmalwiese.de", "www.ausmalwiese.de"].includes(location.hostname)) return;
  if (window.goatcounter || window.GoatCounterSimple) return;

  const panel = document.querySelector("[data-analytics-consent]");
  const allow = document.querySelector("[data-analytics-allow]");
  const deny = document.querySelector("[data-analytics-deny]");
  const settings = document.querySelector("[data-analytics-settings]");
  if (!panel || !allow || !deny || !settings) return; // Fail closed without withdrawal controls.

  const CONSENT_KEY = "ausmalwiese.analytics-consent.v1";
  // A non-unique, host-only preference. Never set an analytics identifier or
  // a positive permission cookie for an undecided browser.
  const OPT_OUT_COOKIE = "__Host-aw-analytics-optout";
  let choice = "";
  let queued = null;
  let attempted = false;

  function readChoice() {
    try {
      const value = window.localStorage?.getItem(CONSENT_KEY);
      return value === "granted" || value === "denied" ? value : "";
    } catch {
      return "";
    }
  }

  function storeChoice(value) {
    choice = value;
    try {
      window.localStorage?.setItem(CONSENT_KEY, value);
    } catch {
      // Explicit current-page choice still applies; next page asks again.
    }
  }

  function syncOptOut(value, explicit = false) {
    // Only preserve an existing refusal or an explicit preference change.
    // No writes from frames or prerendered pages; failures must not affect use.
    if (window.top !== window || document.prerendering
        || document.visibilityState === "prerender") return;
    let skip = null;
    try {
      const storage = window.localStorage;
      if (storage) skip = storage.getItem("skipgc") === "t";
    } catch {}
    const deny = value === "denied" || skip === true;
    if (!deny && !(explicit && value === "granted" && skip === false)) return;
    try {
      document.cookie = OPT_OUT_COOKIE + (deny ? "=1" : "=")
        + "; Path=/; Secure; SameSite=Lax; Max-Age=" + (deny ? "34560000" : "0");
    } catch {}
  }

  function showDecision() {
    panel.hidden = false;
    settings.hidden = true;
  }

  function hideDecision() {
    panel.hidden = true;
    settings.hidden = false;
  }

  function excluded() {
    if (window.top !== window || document.prerendering
        || document.visibilityState === "prerender" || window.navigator?.webdriver) return true;
    // Respect existing browser exclusions from upstream count.js. A legacy
    // toggle link is never itself measured, even when it re-enables tracking.
    try {
      const storage = window.localStorage;
      if (!storage) return true;
      const skipped = storage.getItem("skipgc") === "t";
      if (location.hash === "#toggle-goatcounter") {
        if (skipped) storage.removeItem("skipgc");
        else {
          storage.setItem("skipgc", "t");
          syncOptOut(choice);
        }
        return true;
      }
      return skipped;
    } catch {
      return true;
    }
  }

  function flush() {
    if (choice !== "granted" || !queued) return;
    const payload = queued;
    queued = null; // No retry or fallback after an attempt, including failures.
    try {
      if (excluded()) return;
      const url = new URL("/count", location.origin);
      url.searchParams.set("p", payload);
      // The sole measurement parameter is a canonical page path. No title,
      // attribution, raw query or identifier. Ordinary HTTP headers still
      // reach ingress; the site's Collect settings are separate.
      void window.fetch(url.href, {
        method: "GET", mode: "same-origin", credentials: "omit",
        referrerPolicy: "no-referrer", cache: "no-store", redirect: "error", keepalive: true,
      }).catch(() => {});
    } catch {
      // Optional measurement must never affect site navigation, Like, or printing.
    }
  }

  function track(path) {
    if (attempted) return;
    attempted = true;
    queued = path;
    flush();
  }

  function decide(value) {
    storeChoice(value);
    syncOptOut(value, true);
    hideDecision();
    if (value === "granted") flush();
  }

  allow.addEventListener("click", () => decide("granted"));
  deny.addEventListener("click", () => decide("denied"));
  settings.addEventListener("click", showDecision);

  choice = readChoice();
  syncOptOut(choice);
  if (choice) hideDecision();
  else showDecision();

  const KITA_PATHS = new Set(["/kita", "/kita/herbst", "/en/preschool", "/en/preschool/autumn"]);
  const HOME_PATHS = new Map([
    ["/", "/"], ["/index.html", "/"],
    ["/en/", "/en/"], ["/en/index.html", "/en/"],
  ]);

  window.GoatCounterSimple = {
    home(path = "/") {
      if (!HOME_PATHS.has(path)) return;
      track(HOME_PATHS.get(path));
    },
    detail(id) {
      if (typeof id !== "string" || !/^[0-9]{7}$/.test(id)) return;
      track("/ausmalbild/" + id);
    },
    kita(path) {
      if (!KITA_PATHS.has(path)) return;
      track(path);
    },
  };

  if (HOME_PATHS.has(location.pathname)) {
    window.GoatCounterSimple.home(location.pathname);
  } else if (KITA_PATHS.has(location.pathname)) {
    window.GoatCounterSimple.kita(location.pathname);
  }
})();
