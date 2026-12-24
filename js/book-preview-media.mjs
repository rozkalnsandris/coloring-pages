// #199 pure preview-media resolver for "Mein Malbuch erstellen".
// Artwork preview UI must use published watermarked preview.webp / preview-N.webp,
// never full-resolution print PNGs as display media. No DOM, storage, fetch,
// rendering, ZIP, download, analytics, or print side effects.
import { buildBookPreviewView } from "./book-preview-view.mjs?v=04123c0ecd00a04f";

const ACTIVITY_ID = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
import { indexedMedia, printMedia } from "./activity-media.mjs?v=ed9b2f97f7f8b094";
const SINGLE_PREVIEW = /^\/?media\/([a-z0-9]+(?:-[a-z0-9]+)*)\/preview(?:-[a-f0-9]{64})?\.webp$/;

function canonical(value, pattern, activityId) {
  if (typeof value !== "string") return null;
  const match = pattern.exec(value);
  if (!match || match[0] !== value || match[1] !== activityId) return null;
  return value.startsWith("/") ? value : `/${value}`;
}

function uniqueEntry(catalog, activityId) {
  if (!Array.isArray(catalog) || typeof activityId !== "string" ||
      !ACTIVITY_ID.test(activityId)) {
    throw new TypeError("Fresh catalogue and valid activity ID required");
  }
  const matches = catalog.filter((entry) => entry?.id === activityId);
  if (matches.length !== 1) {
    throw new Error("Preview catalogue entry is missing or ambiguous");
  }
  return matches[0];
}

function validatedPreviewPages(entry, expectedPageCount) {
  const id = entry.id;
  if (Object.hasOwn(entry, "pages")) {
    if (!Array.isArray(entry.pages) ||
        entry.pages.length !== expectedPageCount ||
        expectedPageCount < 1) {
      throw new Error("Preview activity page count changed");
    }
    return entry.pages.map((page, index) => {
      const pageIndex = index + 1;
      const printUrl = printMedia(page?.print, id, pageIndex, expectedPageCount);
      const previewUrl = indexedMedia(page?.preview, id, pageIndex, "preview", expectedPageCount);
      if (!printUrl || !previewUrl) {
        throw new Error("Published multipage preview media is invalid");
      }
      return Object.freeze({ printUrl, previewUrl });
    });
  }

  if (expectedPageCount !== 1) {
    throw new Error("Legacy preview cannot represent multiple pages");
  }
  const printUrl = printMedia(entry.print, id, 1, 1);
  const previewUrl = canonical(entry.preview, SINGLE_PREVIEW, id);
  if (!printUrl || !previewUrl) {
    throw new Error("Published single-page preview media is invalid");
  }
  return [Object.freeze({ printUrl, previewUrl })];
}

export function buildBookPreviewDisplay(plan, cursor, freshCatalog) {
  const view = buildBookPreviewView(plan, cursor);
  if (view.content.kind === "cover") {
    return Object.freeze({
      ...view,
      content: Object.freeze({ ...view.content }),
    });
  }

  const content = view.content;
  const entry = uniqueEntry(freshCatalog, content.activityId);
  const pages = validatedPreviewPages(entry, content.pageCount);
  const page = pages[content.pageIndex - 1];
  const planned = plan.items.filter(item => item.kind === "artwork" && item.activityId === content.activityId);
  if (!page || planned.length !== pages.length || planned.some((item, index) =>
      item.pageIndex !== index + 1 || item.pageCount !== pages.length || item.printUrl !== pages[index].printUrl)) {
    throw new Error("Preview media no longer matches the selected print page");
  }

  return Object.freeze({
    selectionText: view.selectionText,
    pageText: view.pageText,
    previous: view.previous,
    next: view.next,
    content: Object.freeze({
      kind: "artwork",
      activityId: content.activityId,
      pageIndex: content.pageIndex,
      pageCount: content.pageCount,
      previewUrl: page.previewUrl,
    }),
  });
}
