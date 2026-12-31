import test from "node:test";
import assert from "node:assert/strict";
import worker from "../cloudflare/count-worker.mjs";

const ORIGIN = "https://ausmalwiese.de";
const GIF = new Uint8Array([0x47, 0x49, 0x46, 0x38, 0x39, 0x61]);

function setup({ upstreamError = null, upstreamStatus = 200 } = {}) {
  const calls = [];
  const original = globalThis.fetch;
  globalThis.fetch = async (url, init) => {
    calls.push({ url, init });
    if (upstreamError !== null) throw upstreamError;
    return new Response(GIF, {
      status: upstreamStatus,
      headers: { "content-type": "image/gif" },
    });
  };
  return { calls, restore: () => { globalThis.fetch = original; } };
}

function request(path, { origin = ORIGIN, method = "GET", headers = {} } = {}) {
  return new Request(origin + path, { method, headers });
}

async function call(req) {
  const response = await worker.fetch(req, {});
  return { status: response.status, body: new Uint8Array(await response.arrayBuffer()), headers: response.headers };
}

test("every canonical client path is forwarded exactly once with only p", async () => {
  const { calls, restore } = setup();
  try {
    for (const p of ["/", "/en/", "/kita", "/kita/herbst", "/en/preschool", "/en/preschool/autumn", "/ausmalbild/3147286"]) {
      const before = calls.length;
      const { status, headers } = await call(request("/count?p=" + encodeURIComponent(p)));
      assert.equal(status, 200, p);
      assert.equal(headers.get("content-type"), "image/gif", p);
      assert.equal(calls.length, before + 1, p);
      assert.equal(calls[calls.length - 1].url, "https://gc.rozkalns.net/count?p=" + encodeURIComponent(p), p);
      assert.equal(calls[calls.length - 1].init.method, "GET", p);
    }
  } finally {
    restore();
  }
});

test("extra query parameters are dropped, never forwarded", async () => {
  const { calls, restore } = setup();
  try {
    await call(request("/count?p=%2F&r=https%3A%2F%2Fevil.example&q=utm_x&s=800,600"));
    assert.equal(calls.length, 1);
    assert.equal(calls[0].url, "https://gc.rozkalns.net/count?p=%2F");
  } finally {
    restore();
  }
});

test("opt-out cookie blocks forwarding; a cleared cookie does not", async () => {
  const { calls, restore } = setup();
  try {
    const denied = await call(request("/count?p=%2F", {
      headers: { cookie: "__Host-aw-analytics-optout=1" },
    }));
    assert.equal(denied.status, 204);
    assert.equal(calls.length, 0);

    const cleared = await call(request("/count?p=%2F", {
      headers: { cookie: "__Host-aw-analytics-optout=" },
    }));
    assert.equal(cleared.status, 200);
    assert.equal(calls.length, 1);

    const other = await call(request("/count?p=%2F", {
      headers: { cookie: "session=abc; __Host-aw-analytics-optout=1; theme=dark" },
    }));
    assert.equal(other.status, 204);
    assert.equal(calls.length, 1);
  } finally {
    restore();
  }
});

test("non-canonical paths and a missing p are silent no-ops", async () => {
  const { calls, restore } = setup();
  try {
    for (const path of [
      "/count",
      "/count?p=",
      "/count?p=%2Ftiere",
      "/count?p=%2Fseite%2F2",
      "/count?p=%2Fkalender",
      "/count?p=%2Fkita%2Fwinter",
      "/count?p=%2Fausmalbild%2F123456",
      "/count?p=%2Fausmalbild%2F12345678",
      "/count?p=%2Fausmalbild%2Fabcdefg",
      "/count?p=https%3A%2F%2Fevil.example%2F",
    ]) {
      const { status } = await call(request(path));
      assert.equal(status, 204, path);
    }
    assert.equal(calls.length, 0);
  } finally {
    restore();
  }
});

test("only GET /count on the two site origins is served", async () => {
  const { calls, restore } = setup();
  try {
    assert.equal((await call(request("/count?p=%2F", { method: "POST" }))).status, 405);
    assert.equal((await call(request("/other?p=%2F"))).status, 404);
    assert.equal((await call(request("/count?p=%2F", { origin: "https://evil.example" }))).status, 404);
    const www = await call(request("/count?p=%2F", { origin: "https://www.ausmalwiese.de" }));
    assert.equal(www.status, 200);
    assert.equal(calls.length, 1);
  } finally {
    restore();
  }
});

test("visitor user-agent and connecting IP are passed to GoatCounter", async () => {
  const { calls, restore } = setup();
  try {
    await call(request("/count?p=%2F", {
      headers: { "user-agent": "TestBrowser/1.0", "cf-connecting-ip": "203.0.113.7" },
    }));
    assert.equal(calls.length, 1);
    assert.equal(calls[0].init.headers["user-agent"], "TestBrowser/1.0");
    assert.equal(calls[0].init.headers["x-forwarded-for"], "203.0.113.7");
  } finally {
    restore();
  }
});

test("an upstream failure is a silent 204, never an error to the page", async () => {
  const { calls, restore } = setup({ upstreamError: new Error("boom") });
  try {
    const logs = [];
    const original = console.error;
    console.error = (...args) => logs.push(args);
    try {
      const { status } = await call(request("/count?p=%2F"));
      assert.equal(status, 204);
    } finally {
      console.error = original;
    }
    assert.equal(calls.length, 1);
    assert.equal(logs.length, 1);
    assert.deepEqual(logs[0][0], { event: "count_forward_failed" });
  } finally {
    restore();
  }
});
