// Minimal source-only Worker for Ausmalwiese pageview counting (#856).
// Forwards one consent-gated GET /count?p=<canonical path> to the private
// self-hosted GoatCounter on RPi5, reached through a path-restricted
// Cloudflare Tunnel hostname (only /count is exposed there; the tunnel
// ingress sets the GoatCounter vhost header). Nothing is stored or logged
// here; the opt-out cookie set by the consent client is honored at this
// edge as well, and only the p parameter is ever forwarded.
const ORIGINS = new Set(["https://ausmalwiese.de", "https://www.ausmalwiese.de"]);
const GC_COUNT_URL = "https://gc.rozkalns.net/count";
const OPT_OUT_COOKIE = "__Host-aw-analytics-optout";
// Exactly the canonical paths the consent client can send (preview
// analytics): the two homepages, the preschool pages and detail pages.
const STATIC_PATHS = new Set([
  "/",
  "/en/",
  "/kita",
  "/kita/herbst",
  "/en/preschool",
  "/en/preschool/autumn",
]);
const DETAIL_PATH = /^\/ausmalbild\/[0-9]{7}$/;

function empty(status) {
  return new Response(null, {
    status,
    headers: {
      "cache-control": "no-store",
      "x-content-type-options": "nosniff",
      "referrer-policy": "no-referrer",
    },
  });
}

function optedOut(request) {
  const cookie = request.headers.get("cookie") || "";
  for (const part of cookie.split(";")) {
    const eq = part.indexOf("=");
    if (eq < 0) continue;
    if (part.slice(0, eq).trim() === OPT_OUT_COOKIE) {
      return part.slice(eq + 1).trim() !== "";
    }
  }
  return false;
}

function countablePath(value) {
  return typeof value === "string" && (STATIC_PATHS.has(value) || DETAIL_PATH.test(value));
}

async function forward(request, path) {
  const headers = {};
  const ua = request.headers.get("user-agent");
  if (ua) headers["user-agent"] = ua;
  const ip = request.headers.get("cf-connecting-ip");
  if (ip) headers["x-forwarded-for"] = ip;
  let upstream;
  try {
    upstream = await fetch(GC_COUNT_URL + "?p=" + encodeURIComponent(path), {
      method: "GET",
      headers,
      redirect: "error",
    });
  } catch {
    console.error({ event: "count_forward_failed" });
    return empty(204);
  }
  const responseHeaders = new Headers();
  const type = upstream.headers.get("content-type");
  if (type) responseHeaders.set("content-type", type);
  responseHeaders.set("cache-control", "no-store");
  responseHeaders.set("x-content-type-options", "nosniff");
  responseHeaders.set("referrer-policy", "no-referrer");
  return new Response(upstream.body, { status: upstream.status, headers: responseHeaders });
}

export default {
  async fetch(request) {
    const url = new URL(request.url);
    if (!ORIGINS.has(url.origin)) return empty(404);
    if (url.pathname !== "/count") return empty(404);
    if (request.method !== "GET") return empty(405);
    if (optedOut(request)) return empty(204);
    const path = url.searchParams.get("p");
    if (!countablePath(path)) return empty(204);
    return forward(request, path);
  },
};
