// Public catalogue media grammar shared by classic scripts and ES modules.
// This is path validation, not a byte-digest or production availability check.
(() => {
  "use strict";
  const ID = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
  const OPAQUE = /^[0-9]{7}$/;
  const INDEXED = /^\/?media\/([a-z0-9]+(?:-[a-z0-9]+)*)\/(print|preview)-([1-9]|1[0-2])(?:-([a-f0-9]{64}))?\.(png|webp)$/;
  const SAFE_INDEXED = /^\/media\/([a-z0-9]+(?:-[a-z0-9]+)*)\/print-([1-9]|1[0-2])-a4-safe-[a-f0-9]{64}\.png$/;
  const SAFE_SINGLE = /^\/media\/([a-z0-9]+(?:-[a-z0-9]+)*)\/print-a4-safe-[a-f0-9]{64}\.png$/;
  const A4_HASH_SINGLE = /^\/media\/([a-z0-9]+(?:-[a-z0-9]+)*)\/print-a4-[a-f0-9]{64}\.png$/;
  const LEGACY_PRINT = /^\/?media\/([a-z0-9]+(?:-[a-z0-9]+)*)\/print(?:-([a-z0-9]+)|\.[a-f0-9]{64})?\.png$/;
  const FULL_HASH = /^[a-f0-9]{64}$/;
  function exact(pattern, value) {
    if (typeof value !== "string") return null;
    const match = pattern.exec(value);
    return match && match[0] === value ? match : null;
  }
  function rooted(value) {
    return value.startsWith("/") ? value : "/" + value;
  }
  function validSlot(id, index, count) {
    return typeof id === "string" && Boolean(exact(ID, id)) &&
      Number.isInteger(index) && Number.isInteger(count) &&
      index >= 1 && count >= index && count <= 12;
  }
  function indexedMedia(value, id, index, role, count) {
    if (!validSlot(id, index, count) || !["print", "preview"].includes(role)) return null;
    // Historical A4-safe migration changed only the indexed print URL.
    const safe = role === "print" && exact(SAFE_INDEXED, value);
    if (safe && safe[1] === id && Number(safe[2]) === index) return rooted(value);
    const match = exact(INDEXED, value);
    if (!match || match[1] !== id || match[2] !== role ||
        Number(match[3]) !== index || match[5] !== (role === "print" ? "png" : "webp")) return null;
    // The newly introduced indexed hash spelling belongs only to canonical
    // seven-digit multi-page activities and is literally root-relative.
    if (match[4] && (!exact(OPAQUE, id) || count < 2 || !value.startsWith("/"))) return null;
    return rooted(value);
  }
  function printMedia(value, id, index, count) {
    if (!validSlot(id, index, count)) return null;
    const indexed = indexedMedia(value, id, index, "print", count);
    if (indexed) return indexed;
    const safe = exact(SAFE_SINGLE, value);
    if (safe && safe[1] === id && count === 1 && index === 1) return rooted(value);
    // Legacy single-page A4 print spelling without the -safe- infix
    // (lapsa-003). Same shape as SAFE_SINGLE: root-relative, exact ID and a
    // full 64-hex hash, so it is no weaker than the existing A4-safe form.
    const a4 = exact(A4_HASH_SINGLE, value);
    if (a4 && a4[1] === id && count === 1 && index === 1) return rooted(value);
    const match = exact(LEGACY_PRINT, value);
    if (!match || match[1] !== id) return null;
    // Do not reinterpret a wrong numeric slot as a legacy arbitrary suffix.
    if (match[2] && /^[0-9]+$/.test(match[2]) && !exact(FULL_HASH, match[2])) return null;
    // Canonical multi-page entries must keep every ordered slot indexed.
    if (count > 1 && exact(OPAQUE, id)) return null;
    return rooted(value);
  }
  function indexedPages(entry) {
    const pages = entry?.pages;
    if (!Array.isArray(pages) || pages.length < 1 || pages.length > 12) return [];
    const result = Array.from(pages, (page, i) => ({
      preview: indexedMedia(page?.preview, entry.id, i + 1, "preview", pages.length),
      print: indexedMedia(page?.print, entry.id, i + 1, "print", pages.length),
    }));
    return result.some(page => !page.preview || !page.print) ? [] : result;
  }
  globalThis.AusmalActivityMedia = Object.freeze({ indexedMedia, printMedia, indexedPages });
})();
