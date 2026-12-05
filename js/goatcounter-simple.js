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

  function approvedCampaign() {
    const params = new URLSearchParams(location.search);
    if (params.getAll("utm_source").length !== 1 || params.get("utm_source") !== "instagram"
        || params.getAll("utm_medium").length !== 1 || params.get("utm_medium") !== "social"
        || params.getAll("utm_campaign").length !== 1
        || !["profile", "story", "reel"].includes(params.get("utm_campaign"))) return "";
    return params.get("utm_campaign");
  }

  function referrer(campaign) {
    if (campaign) return "Instagram " + campaign;
    try {
      const source = new URL(document.referrer);
      return ["https:", "http:"].includes(source.protocol) ? source.origin : "";
    } catch {
      return "";
    }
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
      const campaign = approvedCampaign();
      const url = new URL("/count", location.origin);
      url.searchParams.set("p", payload.path);
      url.searchParams.set("t", payload.title);
      url.searchParams.set("r", referrer(campaign));
      if (campaign) url.searchParams.set("q", "?utm_source=instagram&utm_medium=social&utm_campaign=" + campaign);
      // Stable upstream /count parameters; no screen size, device identifier,
      // raw query or third-party script. Normal HTTP headers still reach ingress.
      void window.fetch(url.href, {
        method: "GET", mode: "same-origin", credentials: "omit",
        referrerPolicy: "no-referrer", cache: "no-store", redirect: "error", keepalive: true,
      }).catch(() => {});
    } catch {
      // Optional measurement must never affect site navigation, Like, or printing.
    }
  }

  function track(path, title) {
    if (attempted) return;
    attempted = true;
    queued = {path, title};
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

  const KITA_PATH_TITLES = {
    "/kita": "Kita & Vorschule",
    "/kita/herbst": "Herbst – 5 Aktivitäten",
  };

  window.GoatCounterSimple = {
    home() {
      track("/", "Ausmalwiese");
    },
    detail(id, title) {
      if (typeof id !== "string" || !/^[0-9]{7}$/.test(id)) return;
      track("/ausmalbild/" + id, typeof title === "string" ? title.slice(0, 100) : "Ausmalbild");
    },
    kita(path) {
      if (!Object.prototype.hasOwnProperty.call(KITA_PATH_TITLES, path)) return;
      track(path, KITA_PATH_TITLES[path]);
    },
  };

  if (location.pathname === "/" || location.pathname === "/index.html") {
    window.GoatCounterSimple.home();
  } else if (Object.prototype.hasOwnProperty.call(KITA_PATH_TITLES, location.pathname)) {
    window.GoatCounterSimple.kita(location.pathname);
  }
})();
