// Global Pages middleware: server-side unique visitor census.
// Andris decision 2026-12-29 (see functions/_unique-visitors.js).
// Fail-open by design: counting runs in waitUntil after the response is
// produced and can never change, delay or break the response itself.
import { recordUnique } from "./_unique-visitors.js";

const COUNTED_HOSTS = new Set(["ausmalwiese.de", "www.ausmalwiese.de"]);
const EXCLUDED_PATHS = new Set(["/traffic", "/traffic.html", "/stats", "/stats.html"]);

export async function onRequest(context) {
  const response = await context.next();
  try {
    const { request, env } = context;
    const url = new URL(request.url);
    const userAgent = request.headers.get("user-agent") || "";
    const ip = request.headers.get("cf-connecting-ip") || "";
    const purpose = [
      request.headers.get("purpose") || "",
      request.headers.get("sec-purpose") || "",
      request.headers.get("x-moz") || "",
    ].join(" ").toLowerCase();
    const contentType = response.headers.get("content-type") || "";

    const countable =
      env?.DB && env?.VISITOR_HMAC_KEY &&
      request.method === "GET" &&
      COUNTED_HOSTS.has(url.hostname) &&
      !url.pathname.startsWith("/api/") &&
      !EXCLUDED_PATHS.has(url.pathname) &&
      response.status === 200 &&
      contentType.includes("text/html") &&
      !/(prefetch|prerender)/.test(purpose) &&
      request.cf?.botManagement?.verifiedBot !== true &&
      userAgent !== "" &&
      ip !== "";

    if (countable) {
      context.waitUntil(
        recordUnique(env, {
          ip,
          userAgent,
          headers: request.headers,
          cf: request.cf,
          now: new Date(),
        }).catch(() => {}),
      );
    }
  } catch {
    // Census counting must never affect the served response.
  }
  return response;
}
