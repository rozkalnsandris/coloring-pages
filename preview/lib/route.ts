// Static Pages redirects cannot select an HTML file by query string.
// The builder embeds only the published identifiers and active redirects.
//
// Dual-use module: build.ts embeds this file verbatim as the Cloudflare
// Pages _worker.js, so it must remain valid plain JavaScript - erasable
// TypeScript only (no annotations). Types are documented with JSDoc.
/**
 * @param {URL} url
 * @param {Set<string>} ids - published activity IDs
 * @param {Record<string, string>} aliases - retired ID -> current ID
 * @returns {{ status: number, path?: string, location?: string } | null}
 */
export function routeDetail(url, ids, aliases) {
  const match = url.pathname.match(/^\/(en\/)?detail(?:\.html|\/)?$/);
  if (!match) return null;
  const lang = match[1] ? 'en' : 'de';
  const base = lang === 'en' ? '/en/' : '/';
  const args = url.searchParams.getAll('id');
  const id = args[0];
  const missing = { status: 404, path: base + '404' };
  if (args.length !== 1 || !/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(id) || id.length > 80) return missing;
  if (!ids.has(id)) {
    if (!Object.hasOwn(aliases, id) || !ids.has(aliases[id])) return missing;
    url.searchParams.set('id', aliases[id]);
  }
  if (url.pathname !== base + 'detail' || !ids.has(id)) {
    return { status: 301, location: base + 'detail' + url.search };
  }
  return { status: 200, path: '/_sheets/' + lang + '/' + id };
}

/**
 * Pages the old site published but the new one deliberately closes:
 * statistics live only in the admin panel now (decision 2026-12-30).
 * They answer with the same styled 404 as an unknown detail ID, which
 * also keeps them out of the census (it only counts 200 responses).
 * @param {URL} url
 * @returns {{ status: number, path: string } | null}
 */
export function routeClosed(url) {
  const match = url.pathname.match(/^\/(en\/)?(traffic|stats)(?:\.html|\/)?$/);
  if (!match) return null;
  return { status: 404, path: (match[1] ? '/en/' : '/') + '404' };
}

const published = new Set(/*PUBLISHED_IDS*/ []);
const redirects = /*ACTIVE_ALIASES*/ {};
export const protection = {
  'X-Robots-Tag': 'noindex, nofollow',
  'X-Content-Type-Options': 'nosniff',
  'Referrer-Policy': 'same-origin',
  'Cache-Control': 'no-cache',
  'Content-Security-Policy':
    "default-src 'self'; img-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'; object-src 'none'",
};

// Cloudflare JavaScript Detections reads its nonce from the response CSP.
// Add it after fetching the static page, never to a stored HTML file. The
// site's own modules still load under 'self'. Do not relax other policies.
/** @param {Response} response @returns {Response} */
export function withPageNonce(response) {
  const policy = response.headers.get('Content-Security-Policy');
  if (
    !/^text\/html(?:\s*;|$)/i.test(response.headers.get('Content-Type') || '') ||
    (response.status !== 200 && response.status !== 404) ||
    policy !== protection['Content-Security-Policy']
  ) return response;

  const nonce = btoa(String.fromCharCode(...crypto.getRandomValues(new Uint8Array(16))));
  const headers = new Headers(response.headers);
  headers.set('Content-Security-Policy', policy.replace("script-src 'self'", "script-src 'self' 'nonce-" + nonce + "'"));
  headers.set('Cache-Control', 'private, no-cache');
  headers.delete('ETag');
  headers.delete('Last-Modified');
  return new Response(response.body, { status: response.status, statusText: response.statusText, headers });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const route = routeDetail(url, published, redirects) ?? routeClosed(url);
    if (!route) return env.ASSETS.fetch(request);
    if (!['GET', 'HEAD'].includes(request.method)) {
      return new Response(null, { status: 405, headers: { ...protection, Allow: 'GET, HEAD' } });
    }
    if ('location' in route)
      return new Response(null, { status: route.status, headers: { ...protection, Location: route.location } });
    const file = await env.ASSETS.fetch(new Request(new URL(route.path, url), { method: request.method }));
    const headers = new Headers(file.headers);
    for (const [k, v] of Object.entries(protection)) headers.set(k, v);
    if (file.status !== 200) return new Response(null, { status: 502, headers: protection });
    return new Response(file.body, { status: route.status, headers });
  },
};
