// #206 bounded browser-side source for a future basket print session.
// A call prepares a detached, ordered, branded A4 document (QR footer when
// the shared print QR asset preloads, text-only otherwise); it never
// mounts pages, enables a button, opens a print dialog, or records analytics.
import { readStoredBasketIds } from "./print-basket-storage.mjs?v=bed8902f49cbc0a6";
import { prepareBasketPrintMedia } from "./print-basket-print-media.mjs?v=3a50e91f9540f4cb";
import { stagePreparedBasketPrintDocument } from "./print-basket-print-staged-document.mjs?v=5d20024c12fb4586";
import { PRINT_QR_ASSET } from "./print-basket-print-footer.mjs?v=35048dcfc9aa450b";

function sameIds(a, b) {
  return Array.isArray(a) && Array.isArray(b) &&
    a.length === b.length && a.every((v, i) => typeof v === "string" && v === b[i]);
}

function samePages(a, b) {
  return Array.isArray(a) && Array.isArray(b) &&
    a.length === b.length && a.every((p, i) => p &&
      p.activityId === b[i].activityId &&
      p.pageIndex === b[i].pageIndex &&
      p.pageCount === b[i].pageCount &&
      p.printUrl === b[i].printUrl);
}

function checkedOrigin(origin) {
  if (typeof origin !== "string") throw new TypeError("Explicit site origin required");
  const url = new URL(origin);
  if (!["https:", "http:"].includes(url.protocol) ||
      url.username || url.password || url.origin !== origin ||
      url.pathname !== "/" || url.search || url.hash) {
    throw new TypeError("Canonical site origin required");
  }
  return url.origin;
}

// Resolve the shared print QR asset against the checked site origin. The
// German asset path is relative to the origin root; the English build
// rewrites the same literal to a root-relative EN asset.
export function resolveBasketPrintQrUrl(origin) {
  const site = checkedOrigin(origin);
  return PRINT_QR_ASSET.startsWith("/")
    ? site + PRINT_QR_ASSET
    : site + "/" + PRINT_QR_ASSET;
}

function defaultQrImageLoader(url, { signal } = {}) {
  return new Promise((resolve) => {
    if (signal?.aborted) return resolve(false);
    const ImageCtor = globalThis.Image;
    if (typeof ImageCtor !== "function") return resolve(false);
    let image;
    try {
      image = new ImageCtor();
    } catch {
      return resolve(false);
    }
    let settled = false;
    const finish = (ready) => {
      if (settled) return;
      settled = true;
      signal?.removeEventListener?.("abort", onAbort);
      resolve(ready);
    };
    const onAbort = () => finish(false);
    signal?.addEventListener?.("abort", onAbort, { once: true });
    image.decoding = "async";
    image.onload = () => {
      // The asset counts as ready once loaded; a decode() rejection after a
      // successful load must not downgrade an otherwise printable QR.
      if (typeof image.decode !== "function") return finish(true);
      image.decode().then(() => finish(true), () => finish(true));
    };
    image.onerror = () => finish(false);
    try {
      image.src = url;
    } catch {
      finish(false);
    }
  });
}

// Mirror print.js: the QR image is fully loaded BEFORE any footer is staged
// (the print host prints synchronously after staging, so a lazy QR could be
// missing on paper). A failed or unavailable load never blocks printing; it
// only downgrades this job's footers to the text-only branding.
export async function loadBasketPrintQr(
  origin,
  { qrImageLoader, signal } = {},
) {
  const loader = qrImageLoader ?? defaultQrImageLoader;
  if (typeof loader !== "function") {
    throw new TypeError("QR image loader must be a function");
  }
  const qrUrl = resolveBasketPrintQrUrl(origin);
  let qrReady = false;
  try {
    qrReady = !!(await loader(qrUrl, { signal }));
  } catch {
    qrReady = false;
  }
  return Object.freeze({ qrReady, qrUrl });
}

// Caller supplies the current UI basket snapshot. It must not write storage
// or silently reconcile withdrawn activities. Freshly re-read sessionStorage
// both before network work and after all PNGs have been validated and decoded.
// A selection change during any await discards ALL detached canvases on failure.
export async function stageCurrentBasketPrintSession(
  previousBasket, {
    origin = globalThis.location?.origin,
    readIds = readStoredBasketIds,
    fetcher = globalThis.fetch,
    decode,
    blobFactory,
    qrImageLoader,
    documentRef = globalThis.document,
    signal,
  } = {},
) {
  if (typeof readIds !== "function" || typeof fetcher !== "function") {
    throw new TypeError("Browser selection and fetch capabilities required");
  }
  const site = checkedOrigin(origin);
  if (signal?.aborted) throw new Error("Print session aborted");
  const initialIds = readIds();
  if (!sameIds(initialIds, previousBasket?.ids)) {
    throw new Error("Drucksammlung changed; review selection before printing");
  }

  let staged;
  try {
    const url = site + "/catalog.json";
    const response = await fetcher(url, {
      cache: "no-store", credentials: "omit", mode: "same-origin",
      redirect: "error", signal,
    });
    if (signal?.aborted) throw new Error("Print session aborted");
    if (!response || response.status !== 200 || response.redirected ||
        response.url !== url || typeof response.json !== "function") {
      throw new Error("Fresh public catalogue unavailable");
    }
    const freshCatalog = await response.json();
    if (signal?.aborted) throw new Error("Print session aborted");
    if (!Array.isArray(freshCatalog)) throw new TypeError("Fresh catalogue array required");

    // The shared plan enforces a nonempty immutable, published and ordered
    // 1-5 sheet snapshot; the PNG reader is bounded, same-origin and CRC/A4
    // checked. Do not replace this path with thumbnails or private originals.
    const prepared = await prepareBasketPrintMedia(
      initialIds, freshCatalog, previousBasket, { origin: site, fetcher, signal },
    );
    if (signal?.aborted) throw new Error("Print session aborted");
    const qr = await loadBasketPrintQr(site, { qrImageLoader, signal });
    if (signal?.aborted) throw new Error("Print session aborted");
    staged = await stagePreparedBasketPrintDocument(prepared, {
      decode, blobFactory, documentRef, signal,
      qrReady: qr.qrReady, qrUrl: qr.qrUrl,
    });
    if (signal?.aborted ||
        !sameIds(readIds(), initialIds) ||
        !sameIds(previousBasket?.ids, initialIds) ||
        previousBasket?.sheetCount !== staged.plan.sheetCount ||
        !Array.isArray(previousBasket?.droppedIds) ||
        previousBasket.droppedIds.length !== 0 ||
        !samePages(previousBasket?.pages, staged.plan.pages)) {
      throw new Error("Print selection changed during preparation");
    }
    return staged;
  } catch (error) {
    try { staged?.dispose(); } catch { /* already failed, best effort release */ }
    throw error;
  }
}
