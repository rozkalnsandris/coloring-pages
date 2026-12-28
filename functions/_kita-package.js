// Pages route for the German Kita package page.
//
// The package page source is the flat file kita-herbst.html, but its
// canonical public route is the nested /kita/herbst. The nginx origin
// maps that route with an explicit try_files rule; Cloudflare Pages has
// no equivalent, so without this function /kita/herbst fell back to the
// homepage while the URL stayed correct (found live 2026-12-28). The
// English twin needs no function: build_english writes a real nested
// file for /en/preschool/autumn.
//
// The function serves the existing static asset at its pretty path
// /kita-herbst under the canonical /kita/herbst URL with status 200.
// If the asset cannot be loaded it fails open to the normal static
// handling, so a transient asset error never breaks the route harder
// than it already was.
export async function handleKitaPackageRequest(context) {
  const url = new URL(context.request.url);
  try {
    const response = await context.env.ASSETS.fetch(new URL("/kita-herbst", url.origin));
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
