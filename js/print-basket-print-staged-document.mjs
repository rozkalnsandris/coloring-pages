// #206 source-only composition of already validated public A4 print PNGs.
// Caller MUST first use prepareBasketPrintMedia with a fresh catalog and
// unchanged session selection. Nothing here fetches, mounts or prints sheets.
// Up to five native-resolution canvases may consume roughly 174 MiB.
import { decodeBasketPrintMedia } from "./print-basket-print-decode.mjs?v=13ab49917b3df240";
import { stageBasketPrintCanvases } from "./print-basket-print-canvas.mjs?v=82f815201e500f56";
import {
  settleStagedBasketPrintQr,
  stageBasketPrintTextFooters,
} from "./print-basket-print-footer.mjs?v=35048dcfc9aa450b";

// Compose one complete, ordered set of detached A4 sections with safe
// branding. The caller supplies QR readiness/URL only after preloading the
// shared print QR asset in the session layer; without it every footer stays
// text-only. Caller owns result.dispose() after the eventual print/close path.
// Decode closes ImageBitmaps; canvas/footer stages manage their own lifetimes.
// A future UI integration still needs physical/browser pagination and margins QA.
export async function stagePreparedBasketPrintDocument(
  prepared,
  { decode, blobFactory, documentRef = globalThis.document, signal, qrReady = false, qrUrl = "" } = {},
) {
  const decoded = await decodeBasketPrintMedia(prepared, {
    decode, blobFactory, signal,
  });
  let canvases;
  try {
    canvases = stageBasketPrintCanvases(decoded, { documentRef, signal });
    if (signal?.aborted) throw new Error("Print document staging aborted");
    const branded = stageBasketPrintTextFooters(canvases, {
      documentRef, signal, qrReady, qrUrl,
    });
    if (qrReady === true && typeof qrUrl === "string" && qrUrl !== "") {
      // Hand the document over only once its QR footer images report loaded
      // (or have been downgraded to text-only): the print host prints
      // synchronously after staging and cannot wait for a lazy QR.
      await settleStagedBasketPrintQr(branded, { signal });
    }
    return branded;
  } catch (error) {
    // Safe even when the underlying stage already released its resources.
    try { canvases?.dispose(); } catch { /* best effort */ }
    try { decoded.release(); } catch { /* best effort */ }
    throw error;
  }
}
