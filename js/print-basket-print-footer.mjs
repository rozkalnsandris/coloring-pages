// #206 detached branding for already staged native-A4 print canvases.
// Reuse print.js / app.css brand classes. When the session layer has already
// preloaded the shared print QR asset, footers carry the same QR as print.js;
// otherwise they stay text-only. The asset-load decision stays in the session
// layer: this module only builds the footer nodes and, via
// settleStagedBasketPrintQr, waits for those nodes' own images to report
// loaded before the synchronous print host may run.
// No DOM attachment to the document, printing or source change.
const MAX_SHEETS = 5;

// Byte-identical to PRINT_QR_ASSET in print.js so the English build rewrites
// this one literal to the EN QR asset in both places.
export const PRINT_QR_ASSET = "assets/ausmalwiese-qr-dots.svg?v=75b511627ba4d760";

function makeFooter(doc, { withQr = false, qrUrl = "" } = {}) {
  const create = (tag, className = "") => {
    const node = doc.createElement(tag);
    if (!node || typeof node.append !== "function") {
      throw new TypeError("Print footer DOM element unavailable");
    }
    node.className = className;
    return node;
  };
  const footer = create("footer", withQr ? "print-branding has-qr" : "print-branding text-only");
  footer.setAttribute("aria-label", "Ausmalwiese – Malspaß zum Ausdrucken");

  const identity = create("div", "print-brand-identity");
  const paw = create("span", "brand-paw print-brand-paw");
  paw.setAttribute("aria-hidden", "true");
  for (let i = 0; i < 5; i++) paw.append(create("i"));

  const copy = create("div", "print-brand-copy");
  const word = create("span", "brand-word print-brand-word");
  const ausmal = create("span");
  ausmal.textContent = "Ausmal";
  const wiese = create("span", "brand-wiese");
  for (const letter of "wiese") {
    const bold = create("b");
    bold.textContent = letter;
    wiese.append(bold);
  }
  word.append(ausmal, wiese);
  const url = create("span", "print-brand-url");
  url.textContent = "ausmalwiese.de";
  copy.append(word, url);
  identity.append(paw, copy);

  const prompt = create("div", "print-brand-prompt");
  prompt.textContent = "Noch mehr Ausmalbilder?";
  const fallback = create("strong");
  fallback.textContent = withQr ? "Einfach scannen!" : "auf ausmalwiese.de";
  prompt.append(fallback);
  footer.append(identity, prompt);
  if (withQr) {
    const image = create("img", "print-brand-qr");
    image.src = qrUrl;
    image.alt = "QR-Code: https://ausmalwiese.de/q";
    image.width = 76;
    image.height = 76;
    footer.append(image);
  }
  return footer;
}

function checkedRecords(staged) {
  const plan = staged?.plan, sheets = staged?.sheets;
  if (!staged || staged.disposed || typeof staged.dispose !== "function" ||
      !plan || !Array.isArray(plan.pages) ||
      !Number.isInteger(plan.sheetCount) ||
      plan.sheetCount < 1 || plan.sheetCount > MAX_SHEETS ||
      !Array.isArray(sheets) || sheets.length !== plan.sheetCount ||
      plan.pages.length !== plan.sheetCount) {
    throw new TypeError("Complete, undisposed A4 canvas stage required");
  }
  return sheets.map((sheet, index) => {
    const section = sheet?.element;
    const expected = "print-sheet is-" + sheet?.orientation;
    if (!sheet || sheet.page !== plan.pages[index] ||
        !["portrait", "landscape"].includes(sheet.orientation) ||
        !section || section.className !== expected ||
        section.isConnected === true ||
        typeof section.append !== "function") {
      throw new TypeError("Changed or attached staged print sheet");
    }
    return { section, originalClass: expected };
  });
}

// A future, separately reviewed UI owner must test browser pagination and
// invoke one print from a direct visitor click. This function does neither.
// Resource ownership passes to this result (or is released on any failure).
export function stageBasketPrintTextFooters(
  staged, { documentRef = globalThis.document, signal, qrReady = false, qrUrl = "" } = {},
) {
  // QR mode only when the caller both preloaded the asset successfully and
  // supplies its resolved URL; anything else keeps the text-only footer, so a
  // failed QR load can never block or corrupt a print job.
  const withQr = qrReady === true && typeof qrUrl === "string" && qrUrl !== "";
  let records = [];
  let footers = [];
  const cleanup = () => {
    for (let i = 0; i < records.length; i++) {
      try { footers[i]?.remove?.(); } catch { /* best effort */ }
      try { records[i].section.className = records[i].originalClass; } catch { /* best effort */ }
    }
  };
  try {
    if (signal?.aborted) throw new Error("Print footer staging aborted");
    records = checkedRecords(staged);
    if (typeof documentRef?.createElement !== "function") {
      throw new TypeError("Browser document unavailable");
    }
    // Prepare all footers before changing any print sheet.
    footers = records.map(() => makeFooter(documentRef, { withQr, qrUrl }));
    for (let i = 0; i < records.length; i++) {
      if (signal?.aborted) throw new Error("Print footer staging aborted");
      const record = records[i];
      record.section.className = record.originalClass + (withQr ? " has-brand-qr" : " has-text-footer");
      record.section.append(footers[i]);
    }
    if (signal?.aborted) throw new Error("Print footer staging aborted");
    let disposed = false;
    return Object.freeze({
      plan: staged.plan,
      sheets: staged.sheets,
      get disposed() { return disposed || staged.disposed; },
      dispose() {
        if (disposed) return;
        disposed = true;
        cleanup();
        staged.dispose();
      },
    });
  } catch (error) {
    cleanup();
    try { staged?.dispose?.(); } catch { /* best effort */ }
    throw error;
  }
}

const QR_SETTLE_TIMEOUT_MS = 3000;

function childWithClass(node, className) {
  return Array.from(node?.children ?? []).find(
    child => child?.className === className,
  );
}

function footerOf(section) {
  return Array.from(section?.children ?? []).find(
    child => typeof child?.className === "string" &&
      child.className.startsWith("print-branding"),
  );
}

// One staged QR image counts as ready when it reports loaded (mirrors the
// print.js loadImage onload semantics). A bounded wait keeps a stalled asset
// from ever blocking the print job.
function qrImageReady(image) {
  if (!image || image.complete === undefined) {
    // Non-DOM test double: there is no load lifecycle to wait for.
    return Promise.resolve(true);
  }
  if (image.complete) return Promise.resolve(image.naturalWidth > 0);
  return new Promise((resolve) => {
    let done = false;
    const finish = (ready) => {
      if (done) return;
      done = true;
      image.removeEventListener?.("load", onLoad);
      image.removeEventListener?.("error", onError);
      resolve(ready);
    };
    const onLoad = () => finish(image.naturalWidth > 0);
    const onError = () => finish(false);
    image.addEventListener?.("load", onLoad);
    image.addEventListener?.("error", onError);
    if (typeof image.decode === "function") {
      image.decode().then(
        () => finish(image.naturalWidth > 0),
        () => { /* the load/error/timeout paths still decide */ },
      );
    }
    setTimeout(
      () => finish(image.complete === true && image.naturalWidth > 0),
      QR_SETTLE_TIMEOUT_MS,
    );
  });
}

function downgradeQrFooter(section, footer) {
  try { childWithClass(footer, "print-brand-qr")?.remove?.(); } catch { /* best effort */ }
  const prompt = childWithClass(footer, "print-brand-prompt");
  const strong = Array.from(prompt?.children ?? []).find(
    child => child?.tag === "strong" || child?.tagName === "STRONG",
  );
  if (strong) strong.textContent = "auf ausmalwiese.de";
  footer.className = "print-branding text-only";
  section.className = section.className.replace(" has-brand-qr", " has-text-footer");
}

// The footer QR <img> nodes are created during staging, after the session
// preload: even with a warm cache the browser needs an async turn before
// they report loaded, and the print host prints synchronously after staging.
// Await every QR image here; if any fails, downgrade the WHOLE job to the
// text-only branding in place, so the print lifecycle still sees exactly one
// consistent footer variant and printing is never blocked by the QR.
export async function settleStagedBasketPrintQr(staged, { signal } = {}) {
  if (signal?.aborted) throw new Error("Print footer QR settle aborted");
  const jobs = [];
  for (const sheet of staged?.sheets ?? []) {
    const section = sheet?.element;
    const footer = footerOf(section);
    if (!footer || footer.className !== "print-branding has-qr") continue;
    jobs.push({ section, footer, image: childWithClass(footer, "print-brand-qr") });
  }
  if (!jobs.length) return staged;
  const ready = await Promise.all(jobs.map(job => qrImageReady(job.image)));
  if (signal?.aborted) throw new Error("Print footer QR settle aborted");
  if (ready.every(Boolean)) return staged;
  for (const job of jobs) downgradeQrFooter(job.section, job.footer);
  return staged;
}
