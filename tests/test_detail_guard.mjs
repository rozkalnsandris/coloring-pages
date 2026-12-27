import test from "node:test";
import assert from "node:assert/strict";
import { handleDetailRequest } from "../functions/_detail-guard.js";

const ORIGIN = "https://ausmalwiese.de";
const catalogBody = JSON.stringify([{ id: "0054221" }, { id: "7297970" }]);
const aliasBody = JSON.stringify({
  aliases: [{ old_id: "old-slug-001", new_id: "0054221" }],
});

function mockEnv({ failCatalog = false } = {}) {
  return {
    ASSETS: {
      async fetch(url) {
        const path = new URL(url).pathname;
        if (path === "/catalog.json") {
          if (failCatalog) return new Response("boom", { status: 500 });
          return new Response(catalogBody, { status: 200 });
        }
        if (path === "/legacy-id-aliases.json") {
          return new Response(aliasBody, { status: 200 });
        }
        return new Response("missing", { status: 404 });
      },
    },
  };
}

function mockContext(url, env) {
  return {
    request: new Request(url),
    env,
    nextCalls: 0,
    async next() {
      this.nextCalls += 1;
      return new Response("SHELL", { status: 200 });
    },
  };
}

test("known catalogue ID passes through to the static shell", async () => {
  const context = mockContext(`${ORIGIN}/detail?id=0054221`, mockEnv());
  const response = await handleDetailRequest(context, "de");
  assert.equal(context.nextCalls, 1);
  assert.equal(await response.text(), "SHELL");
});

test("legacy alias ID redirects 301 to the canonical clean URL", async () => {
  const context = mockContext(`${ORIGIN}/detail?id=old-slug-001`, mockEnv());
  const response = await handleDetailRequest(context, "de");
  assert.equal(response.status, 301);
  assert.equal(response.headers.get("location"), `${ORIGIN}/detail?id=0054221`);
});

test("legacy alias ID on the English route keeps the /en prefix", async () => {
  const context = mockContext(`${ORIGIN}/en/detail?id=old-slug-001`, mockEnv());
  const response = await handleDetailRequest(context, "en");
  assert.equal(response.status, 301);
  assert.equal(response.headers.get("location"), `${ORIGIN}/en/detail?id=0054221`);
});

test("unknown ID gets a real 404 with noindex", async () => {
  const context = mockContext(`${ORIGIN}/detail?id=1059`, mockEnv());
  const response = await handleDetailRequest(context, "de");
  assert.equal(context.nextCalls, 0);
  assert.equal(response.status, 404);
  assert.equal(response.headers.get("x-robots-tag"), "noindex");
});

test("missing ID gets a real 404 with noindex", async () => {
  const context = mockContext(`${ORIGIN}/en/detail`, mockEnv());
  const response = await handleDetailRequest(context, "en");
  assert.equal(response.status, 404);
  assert.equal(response.headers.get("x-robots-tag"), "noindex");
});

test("catalogue load failure fails open to the static shell", async () => {
  const fresh = await import("../functions/_detail-guard.js?failopen=1");
  const context = mockContext(`${ORIGIN}/detail?id=0054221`, mockEnv({ failCatalog: true }));
  const response = await fresh.handleDetailRequest(context, "de");
  assert.equal(context.nextCalls, 1);
  assert.equal(response.status, 200);
});
