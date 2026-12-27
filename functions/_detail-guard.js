// Shared guard for the Cloudflare Pages Functions on /detail and /en/detail.
//
// The detail page is a single static shell for every catalogue entry, so
// without this guard any invented ?id= answered 200 with the same empty
// shell -- the duplicates Google Search Console reported. The guard checks
// the requested ID against the published catalogue (served as a static
// asset next to this function):
//   - known catalogue ID       -> pass through to the static detail shell
//   - known legacy alias ID    -> 301 to the canonical ID (the alias table
//                                 previously only redirected on the nginx
//                                 origin, never on Pages)
//   - anything else / no ID    -> a real 404 with noindex
// If the catalogue cannot be loaded the guard fails open (static shell),
// so a transient asset error can never take valid detail pages down.
let dataPromise = null;

function loadData(env, origin) {
  if (!dataPromise) {
    dataPromise = (async () => {
      const [catalogResponse, aliasResponse] = await Promise.all([
        env.ASSETS.fetch(new URL("/catalog.json", origin)),
        env.ASSETS.fetch(new URL("/legacy-id-aliases.json", origin)),
      ]);
      if (!catalogResponse.ok) throw new Error("catalogue unavailable");
      const catalog = await catalogResponse.json();
      if (!Array.isArray(catalog)) throw new Error("catalogue invalid");
      const ids = new Set();
      for (const entry of catalog) {
        if (entry && typeof entry.id === "string") ids.add(entry.id);
      }
      const aliases = new Map();
      if (aliasResponse.ok) {
        const aliasDoc = await aliasResponse.json();
        for (const alias of aliasDoc?.aliases ?? []) {
          if (alias?.old_id && alias?.new_id) aliases.set(alias.old_id, alias.new_id);
        }
      }
      return { ids, aliases };
    })();
    // Never cache a failure for the lifetime of the isolate.
    dataPromise.catch(() => { dataPromise = null; });
  }
  return dataPromise;
}

const NOT_FOUND = {
  de: {
    lang: "de",
    title: "Seite nicht gefunden | Ausmalwiese",
    heading: "Diese Malvorlage gibt es nicht",
    text: "Die gesuchte Seite wurde nicht gefunden. In der Übersicht findest du alle kostenlosen Malvorlagen.",
    home: "/",
    homeLabel: "Zur Übersicht",
  },
  en: {
    lang: "en",
    title: "Page not found | Ausmalwiese",
    heading: "This coloring page does not exist",
    text: "The page you requested was not found. Browse all free coloring pages in the gallery.",
    home: "/en/",
    homeLabel: "Browse all coloring pages",
  },
};

function notFoundPage(locale) {
  const copy = NOT_FOUND[locale];
  const body = `<!doctype html>
<html lang="${copy.lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>${copy.title}</title>
</head>
<body>
<main>
<h1>${copy.heading}</h1>
<p>${copy.text}</p>
<p><a href="${copy.home}">${copy.homeLabel}</a></p>
</main>
</body>
</html>
`;
  return new Response(body, {
    status: 404,
    headers: {
      "content-type": "text/html; charset=utf-8",
      "x-robots-tag": "noindex",
      "cache-control": "public, max-age=0, must-revalidate",
    },
  });
}

export async function handleDetailRequest(context, locale) {
  const url = new URL(context.request.url);
  const id = url.searchParams.get("id");
  if (id) {
    let data = null;
    try {
      data = await loadData(context.env, url.origin);
    } catch {
      data = null; // fail open: serve the static shell as before
    }
    if (data) {
      if (data.ids.has(id)) return context.next();
      const target = data.aliases.get(id);
      if (target && data.ids.has(target)) {
        const prefix = locale === "en" ? "/en" : "";
        return Response.redirect(
          `${url.origin}${prefix}/detail?id=${encodeURIComponent(target)}`,
          301,
        );
      }
      return notFoundPage(locale);
    }
    return context.next();
  }
  return notFoundPage(locale);
}
