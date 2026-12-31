// GoatCounter SIMPLE consent + counting, ported from js/goatcounter-simple.js
// (#442) into the preview architecture. Visitor-visible behavior is identical:
// consent-gated, the same storage key, the same opt-out cookie name and
// semantics, the same canonical count paths. Transport: the browser sends the
// single count GET directly to our self-hosted GoatCounter endpoint
// (gc.rozkalns.net, a tunnel hostname restricted to exactly this path). The
// same-origin edge forwarder (#858) could not fetch that tunnel hostname from
// inside Cloudflare, so the minimized direct call replaces it; the endpoint
// is our own server, as the consent text says.
// The old script-tag opt-in (data-goatcounter-simple="consent") is replaced
// by this module's import in app.mjs; every other gate is unchanged.

export const CONSENT_KEY = 'ausmalwiese.analytics-consent.v1';
// A non-unique, host-only preference. Never set an analytics identifier or
// a positive permission cookie for an undecided browser.
export const OPT_OUT_COOKIE = '__Host-aw-analytics-optout';
// The only measurement endpoint: our self-hosted GoatCounter, reachable
// through a tunnel hostname that exposes nothing but this one path.
export const COUNT_URL = 'https://gc.rozkalns.net/count';

const HOME_PATHS = new Map([
  ['/', '/'],
  ['/index.html', '/'],
  ['/en/', '/en/'],
  ['/en/index.html', '/en/'],
]);
const KITA_PATHS = new Set(['/kita', '/kita/herbst', '/en/preschool', '/en/preschool/autumn']);

/** @param {string} path @returns {string | null} canonical home path or null */
export function homeCountPath(path) {
  return HOME_PATHS.get(path) ?? null;
}

/** @param {string} path @returns {string | null} the path itself when it is a counted preschool page */
export function kitaCountPath(path) {
  return KITA_PATHS.has(path) ? path : null;
}

/** @param {unknown} id @returns {string | null} canonical detail count path for a 7-digit id */
export function detailCountPath(id) {
  return typeof id === 'string' && /^[0-9]{7}$/.test(id) ? '/ausmalbild/' + id : null;
}

/**
 * The opt-out cookie write for a choice, or null when nothing may be
 * written: a refusal (stored, explicit or via skipgc) sets the cookie for
 * 400 days; only an explicit grant with skipgc readably off clears it.
 * @param {string} choice @param {boolean | null} skip @param {boolean} [explicit]
 * @returns {string | null} full document.cookie value
 */
export function optOutCookie(choice, skip, explicit = false) {
  const deny = choice === 'denied' || skip === true;
  if (!deny && !(explicit && choice === 'granted' && skip === false)) return null;
  return (
    OPT_OUT_COOKIE +
    (deny ? '=1' : '=') +
    '; Path=/; Secure; SameSite=Lax; Max-Age=' +
    (deny ? '34560000' : '0')
  );
}

/**
 * @typedef {object} AnalyticsEnv
 * @property {{ origin: string, pathname: string, hash: string }} location
 * @property {{ getItem(key: string): string | null, setItem(key: string, value: string): void, removeItem(key: string): void } | null} storage
 * @property {(url: string) => void} send one fire-and-forget GET
 * @property {(cookie: string) => void} setCookie writes one document.cookie value
 * @property {boolean} top window is the top frame
 * @property {boolean} prerendering document is prerendering
 * @property {string} visibilityState
 * @property {boolean} webdriver
 * @property {() => void} showDecision
 * @property {() => void} hideDecision
 */

/**
 * The consent state machine of the legacy client, with the browser surface
 * injected so tests can drive it. Auto-counts home and preschool pages by
 * pathname, exactly like the legacy script; detail pages go through
 * detail(id), as detail.js did.
 * @param {AnalyticsEnv} env
 * @returns {{ home(path?: string): void, detail(id: unknown): void, kita(path: string): void, decide(value: string): void }}
 */
export function createAnalytics(env) {
  let choice = '';
  /** @type {string | null} */
  let queued = null;
  let attempted = false;

  function readChoice() {
    try {
      const value = env.storage?.getItem(CONSENT_KEY);
      return value === 'granted' || value === 'denied' ? value : '';
    } catch {
      return '';
    }
  }

  /** @param {string} value */
  function storeChoice(value) {
    choice = value;
    try {
      env.storage?.setItem(CONSENT_KEY, value);
    } catch {
      // Explicit current-page choice still applies; next page asks again.
    }
  }

  /** @param {string} value @param {boolean} [explicit] */
  function syncOptOut(value, explicit = false) {
    // Only preserve an existing refusal or an explicit preference change.
    // No writes from frames or prerendered pages; failures must not affect use.
    if (!env.top || env.prerendering || env.visibilityState === 'prerender') return;
    /** @type {boolean | null} */
    let skip = null;
    try {
      if (env.storage) skip = env.storage.getItem('skipgc') === 't';
    } catch {}
    const cookie = optOutCookie(value, skip, explicit);
    if (cookie) {
      try {
        env.setCookie(cookie);
      } catch {}
    }
  }

  function excluded() {
    if (!env.top || env.prerendering || env.visibilityState === 'prerender' || env.webdriver)
      return true;
    // Respect existing browser exclusions from upstream count.js. A legacy
    // toggle link is never itself measured, even when it re-enables tracking.
    try {
      if (!env.storage) return true;
      const skipped = env.storage.getItem('skipgc') === 't';
      if (env.location.hash === '#toggle-goatcounter') {
        if (skipped) env.storage.removeItem('skipgc');
        else {
          env.storage.setItem('skipgc', 't');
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
    if (choice !== 'granted' || !queued) return;
    const payload = queued;
    queued = null; // No retry or fallback after an attempt, including failures.
    try {
      if (excluded()) return;
      const url = new URL(COUNT_URL);
      url.searchParams.set('p', payload);
      // The sole measurement parameter is a canonical page path. No title,
      // attribution, raw query or identifier. Ordinary HTTP headers still
      // reach ingress; the site's Collect settings are separate.
      env.send(url.href);
    } catch {
      // Optional measurement must never affect site navigation, Like, or printing.
    }
  }

  /** @param {string} path */
  function track(path) {
    if (attempted) return;
    attempted = true;
    queued = path;
    flush();
  }

  /** @param {string} value */
  function decide(value) {
    storeChoice(value);
    syncOptOut(value, true);
    env.hideDecision();
    if (value === 'granted') flush();
  }

  choice = readChoice();
  syncOptOut(choice);
  if (choice) env.hideDecision();
  else env.showDecision();

  const api = {
    /** @param {string} [path] */
    home(path = '/') {
      const counted = homeCountPath(path);
      if (counted) track(counted);
    },
    /** @param {unknown} id */
    detail(id) {
      const counted = detailCountPath(id);
      if (counted) track(counted);
    },
    /** @param {string} path */
    kita(path) {
      const counted = kitaCountPath(path);
      if (counted) track(counted);
    },
    decide,
  };

  if (HOME_PATHS.has(env.location.pathname)) api.home(env.location.pathname);
  else if (KITA_PATHS.has(env.location.pathname)) api.kita(env.location.pathname);
  return api;
}

/**
 * Browser glue: the legacy activation gates and DOM wiring. Runs only on
 * the production host over https, fails closed when the withdrawal
 * controls are missing, and never counts from the LAN preview.
 * @param {string} [activityId] detail page activity id, when on one
 * @returns {ReturnType<typeof createAnalytics> | undefined}
 */
export function initAnalytics(activityId) {
  if (
    location.protocol !== 'https:' ||
    !['ausmalwiese.de', 'www.ausmalwiese.de'].includes(location.hostname)
  )
    return;
  const win = /** @type {any} */ (window);
  if (win.goatcounter || win.GoatCounterSimple) return;
  const panel = /** @type {HTMLElement | null} */ (document.querySelector('[data-analytics-consent]'));
  const allow = /** @type {HTMLElement | null} */ (document.querySelector('[data-analytics-allow]'));
  const deny = /** @type {HTMLElement | null} */ (document.querySelector('[data-analytics-deny]'));
  const settings = /** @type {HTMLElement | null} */ (document.querySelector('[data-analytics-settings]'));
  if (!panel || !allow || !deny || !settings) return; // Fail closed without withdrawal controls.
  const inline = panel.closest('main.home');
  let returnToSettings = false;
  const showDecision = () => {
    panel.hidden = false;
    settings.hidden = true;
  };
  const hideDecision = () => {
    panel.hidden = true;
    settings.hidden = false;
    if (returnToSettings) {
      returnToSettings = false;
      settings.focus();
    }
  };
  /** @type {AnalyticsEnv['storage']} */
  let storage = null;
  try {
    storage = window.localStorage;
  } catch {}
  const api = createAnalytics({
    location,
    storage,
    send: (url) => {
      void window
        .fetch(url, {
          method: 'GET',
          mode: 'no-cors',
          credentials: 'omit',
          referrerPolicy: 'no-referrer',
          cache: 'no-store',
          keepalive: true,
        })
        .catch(() => {});
    },
    setCookie: (cookie) => {
      document.cookie = cookie;
    },
    // Live getters: the legacy client re-read these at every check, and a
    // prerendered page changes state when it is activated.
    get top() {
      return window.top === window;
    },
    get prerendering() {
      return Boolean(/** @type {any} */ (document).prerendering);
    },
    get visibilityState() {
      return document.visibilityState;
    },
    get webdriver() {
      return Boolean(window.navigator?.webdriver);
    },
    showDecision,
    hideDecision,
  });
  win.GoatCounterSimple = api;
  allow.addEventListener('click', () => api.decide('granted'));
  deny.addEventListener('click', () => api.decide('denied'));
  settings.addEventListener('click', () => {
    showDecision();
    // On the home page the two controls are several screens apart.
    if (inline) {
      returnToSettings = true;
      panel.tabIndex = -1;
      panel.focus({ preventScroll: true });
      panel.scrollIntoView({ block: 'center', behavior: 'instant' });
    }
  });
  if (activityId) api.detail(activityId);
  return api;
}
