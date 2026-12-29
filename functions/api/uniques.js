// Read-only endpoint for the Traffic dashboard: unique visitor census
// totals (today / this ISO week / this calendar month + history).
// Data comes from functions/_unique-visitors.js (server-side HMAC census,
// Andris decision 2026-12-29). No visitor-level data is ever returned.
import { readUniques } from "../_unique-visitors.js";

function json(body, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      "content-type": "application/json; charset=utf-8",
      "cache-control": "no-store",
      // The zone cache rule caches responses despite origin no-store
      // (observed live 2026-12-29: cf-cache-status HIT with a frozen
      // generated_at). The Cloudflare-specific headers below instruct the
      // edge itself not to store this response.
      "cdn-cache-control": "no-store",
      "cloudflare-cdn-cache-control": "no-store",
      "x-robots-tag": "noindex",
    },
  });
}

export async function onRequestGet(context) {
  const { env } = context;
  if (!env?.DB) return json({ error: "uniques_not_configured" }, 503);
  try {
    const data = await readUniques(env, new Date());
    return json(data);
  } catch {
    return json({ error: "uniques_unavailable" }, 500);
  }
}

export async function onRequest(context) {
  if (context.request.method !== "GET") {
    return json({ error: "method_not_allowed" }, 405);
  }
  return onRequestGet(context);
}
