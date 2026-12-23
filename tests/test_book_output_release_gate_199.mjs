import test from "node:test";
import assert from "node:assert/strict";
import {
  BOOK_COVER_BROWSER_RENDER_OPTIONS,
  BOOK_OUTPUT_ACTIVE_RELEASE,
  BOOK_OUTPUT_QA_OVERRIDE_KEY,
  BOOK_OUTPUT_RELEASE,
  planBookOutputControls,
  resolveBookOutputRelease,
} from "../js/book-output-release-gate.mjs";

test("production release flags enable covered ZIP and combined printing (#508, 2026-12-23)", () => {
  assert.deepEqual(BOOK_OUTPUT_RELEASE, {
    coveredZip: true,
    combinedPrint: true,
  });
  assert.equal(Object.isFrozen(BOOK_OUTPUT_RELEASE), true);

  const plain = planBookOutputControls({
    basketSheetCount: 3,
    coverEnabled: false,
  });
  assert.equal(plain.zipEnabled, true, "existing coverless ZIP remains available");
  assert.equal(plain.printEnabled, true);
  assert.equal(plain.zipStatus, "");
  assert.equal(plain.printStatus, "");

  const covered = planBookOutputControls({
    basketSheetCount: 3,
    coverEnabled: true,
  });
  assert.equal(covered.zipEnabled, true);
  assert.equal(covered.printEnabled, true);
  assert.equal(covered.zipStatus, "");
  assert.equal(covered.printStatus, "");
});

test("production active release ignores QA override outside loopback", () => {
  assert.deepEqual(BOOK_OUTPUT_ACTIVE_RELEASE, BOOK_OUTPUT_RELEASE);
  assert.equal(BOOK_OUTPUT_QA_OVERRIDE_KEY, "__AUSMALWIESE_BOOK_OUTPUT_QA_RELEASE__");

  const override = { coveredZip: true, combinedPrint: true };
  assert.deepEqual(resolveBookOutputRelease({
    locationRef: { protocol: "https:", hostname: "ausmalwiese.de" },
    override,
  }), BOOK_OUTPUT_RELEASE);
  assert.deepEqual(resolveBookOutputRelease({
    locationRef: { protocol: "http:", hostname: "example.test" },
    override,
  }), BOOK_OUTPUT_RELEASE);
});

test("loopback QA override resolves independently of the released production flags", () => {
  const release = resolveBookOutputRelease({
    locationRef: { protocol: "http:", hostname: "127.0.0.1" },
    override: { coveredZip: true, combinedPrint: true },
  });
  assert.deepEqual(release, { coveredZip: true, combinedPrint: true });
  assert.equal(Object.isFrozen(release), true);
  assert.deepEqual(BOOK_OUTPUT_RELEASE, { coveredZip: true, combinedPrint: true });

  assert.throws(() => resolveBookOutputRelease({
    locationRef: { protocol: "http:", hostname: "localhost" },
    override: { combinedPrint: true },
  }), TypeError);
});

test("hypothetical reviewed release can enable only the explicitly approved action", () => {
  const coveredZipOnly = planBookOutputControls({
    basketSheetCount: 2,
    coverEnabled: true,
    release: { coveredZip: true, combinedPrint: false },
  });
  assert.equal(coveredZipOnly.zipEnabled, true);
  assert.equal(coveredZipOnly.printEnabled, false);
  assert.equal(coveredZipOnly.zipStatus, "");

  const fullyReleased = planBookOutputControls({
    basketSheetCount: 2,
    coverEnabled: true,
    release: { coveredZip: true, combinedPrint: true },
  });
  assert.equal(fullyReleased.zipEnabled, true);
  assert.equal(fullyReleased.printEnabled, true);
  assert.equal(fullyReleased.printStatus, "");
});

test("empty or busy state disables every output even under hypothetical release", () => {
  const release = { coveredZip: true, combinedPrint: true };
  for (const state of [
    { basketSheetCount: 0, coverEnabled: false, busy: false },
    { basketSheetCount: 3, coverEnabled: false, busy: true },
    { basketSheetCount: 3, coverEnabled: true, busy: true },
  ]) {
    const result = planBookOutputControls({ ...state, release });
    assert.equal(result.zipEnabled, false);
    assert.equal(result.printEnabled, false);
  }
});

test("browser cover render options are fixed, finite and privacy-neutral", () => {
  assert.deepEqual(BOOK_COVER_BROWSER_RENDER_OPTIONS, {
    strokeWidthPx: 20,
    lineGapPx: 120,
  });
  assert.equal(Object.isFrozen(BOOK_COVER_BROWSER_RENDER_OPTIONS), true);
  assert.equal(JSON.stringify(BOOK_COVER_BROWSER_RENDER_OPTIONS).includes("name"), false);
  assert.equal(JSON.stringify(BOOK_COVER_BROWSER_RENDER_OPTIONS).includes("title"), false);
});

test("invalid control/release state fails closed", () => {
  for (const input of [
    undefined,
    {},
    { basketSheetCount: -1, coverEnabled: false },
    { basketSheetCount: 6, coverEnabled: false },
    { basketSheetCount: 1.5, coverEnabled: false },
    { basketSheetCount: 1, coverEnabled: "yes" },
    { basketSheetCount: 1, coverEnabled: false, busy: 1 },
    {
      basketSheetCount: 1,
      coverEnabled: false,
      release: { coveredZip: true },
    },
  ]) {
    assert.throws(() => planBookOutputControls(input), TypeError);
  }
});
