import { reconcileBasket } from "./print-basket-selection.mjs?v=5381a943042c4360";
import { translateLegacyBasketIds } from "./legacy-id-aliases.mjs?v=5f9808ed148279de";

export const BASKET_STORAGE_KEY = "ausmalwiese-print-basket-v1";
// Until the English build stopped swapping in its own storage key
// (ausmalwiese-print-basket-en-v1), DE and EN baskets lived apart in the
// same tab. That key is read once as a fallback and migrated, never written.
const LEGACY_EN_BASKET_STORAGE_KEY = "ausmalwiese-print-basket-en-v1";
const MAX_STORED_ACTIVITIES = 5;
const ACTIVITY_ID = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;

function sessionStore() {
  const storage = globalThis.sessionStorage;
  if (
    !storage ||
    typeof storage.getItem !== "function" ||
    typeof storage.setItem !== "function" ||
    typeof storage.removeItem !== "function"
  ) {
    throw new TypeError("sessionStorage unavailable");
  }
  return storage;
}

function validateIds(ids) {
  if (!Array.isArray(ids)) throw new TypeError("Basket storage must contain an ID array");
  if (ids.length > MAX_STORED_ACTIVITIES) throw new RangeError("Stored basket exceeds activity limit");

  const seen = new Set();
  for (const id of ids) {
    if (typeof id !== "string" || !ACTIVITY_ID.test(id)) {
      throw new TypeError("Stored basket contains an invalid catalogue ID");
    }
    if (seen.has(id)) throw new TypeError("Stored basket contains duplicate catalogue IDs");
    seen.add(id);
  }
  return [...ids];
}

export function readStoredBasketIds() {
  const storage = sessionStore();
  const raw = storage.getItem(BASKET_STORAGE_KEY);
  if (raw === null) {
    const legacyRaw = storage.getItem(LEGACY_EN_BASKET_STORAGE_KEY);
    if (legacyRaw === null) return [];
    let legacyIds;
    try {
      legacyIds = validateIds(JSON.parse(legacyRaw));
    } catch {
      storage.removeItem(LEGACY_EN_BASKET_STORAGE_KEY);
      return [];
    }
    if (legacyIds.length) storage.setItem(BASKET_STORAGE_KEY, JSON.stringify(legacyIds));
    storage.removeItem(LEGACY_EN_BASKET_STORAGE_KEY);
    return legacyIds;
  }

  let parsed;
  try {
    parsed = JSON.parse(raw);
  } catch {
    throw new TypeError("Stored basket JSON is invalid");
  }
  return validateIds(parsed);
}

export function writeStoredBasketIds(ids) {
  const valid = validateIds(ids);
  const storage = sessionStore();
  if (!valid.length) storage.removeItem(BASKET_STORAGE_KEY);
  else storage.setItem(BASKET_STORAGE_KEY, JSON.stringify(valid));
  return valid;
}

export function clearStoredBasketIds() {
  const storage = sessionStore();
  storage.removeItem(BASKET_STORAGE_KEY);
  storage.removeItem(LEGACY_EN_BASKET_STORAGE_KEY);
}

export function restoreStoredBasket(catalog, aliasDocument = null) {
  const savedIds = readStoredBasketIds();
  const translated = translateLegacyBasketIds(savedIds, catalog, aliasDocument);
  const state = reconcileBasket(translated.ids, catalog);

  // Alias translation happens before fresh-catalogue pruning. The old ID is
  // retained until its exact new target exists, so pre-cutover deploys are safe.
  if (translated.changed || state.droppedIds.length) writeStoredBasketIds(state.ids);
  return state;
}
