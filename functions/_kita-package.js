// Pages route for the German Kita package pages.
//
// The package page sources are flat files (kita-herbst.html,
// kita-winter.html), but their canonical public routes are nested
// (/kita/herbst, /kita/winter). The nginx origin maps those routes with
// explicit try_files rules; Cloudflare Pages has no equivalent, so
// without this function /kita/herbst fell back to the homepage while the
// URL stayed correct (found live 2026-12-28). The English twins need no
// function: build_english writes real nested files for them.
//
// The function serves the existing static asset at its pretty path
// (/kita-<slug>) under the canonical /kita/<slug> URL with status 200.
// If the asset cannot be loaded it fails open to the normal static
// handling, so a transient asset error never breaks the route harder
// than it already was.
export async function handleKitaPackageRequest(context) {
  const url = new URL(context.request.url);
  const slug = url.pathname.split('/').filter(Boolean).pop() || '';
  try {
    const response = await context.env.ASSETS.fetch(new URL('/kita-' + slug, url.origin));
    if (response.ok) {
      return new Response(response.body, {
        status: 200,
        headers: response.headers,
      });
    }
  } catch {
    // fall through to the static handling below
  }
  return context.next();
}
