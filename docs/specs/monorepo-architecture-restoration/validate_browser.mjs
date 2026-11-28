// Read-only UI/HTTP checks using the existing backoffice Playwright dependency.
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { join } from "node:path";

const require = createRequire(new URL("../../../uis/backoffice/package.json", import.meta.url));
const { chromium } = require("@playwright/test");
const [website, backoffice, api, output] = process.argv.slice(2);
for (const value of [website, backoffice, api]) {
  assert(["localhost", "127.0.0.1"].includes(new URL(value).hostname), "Loopback validation only");
}
assert(output?.startsWith("/private/tmp/"), "Evidence must be outside the repository");
await mkdir(output, { recursive: true });
const results = { checks: [], pageErrors: [], screenshots: [] };
const checked = (name) => results.checks.push(name);
const canonical = (value) => Array.isArray(value) ? value.map(canonical) :
  value && typeof value === "object" ? Object.fromEntries(Object.keys(value).sort().map(key => [key, canonical(value[key])])) : value;
const response = await fetch(`${api}/status`);
assert.equal(response.status, 200);
assert.equal((await response.json()).database, "connected");
checked("API and PostgreSQL connected");
const baseline = JSON.parse(await readFile(new URL("openapi-baseline.json", import.meta.url), "utf8"));
assert.deepEqual(canonical(await (await fetch(`${api}/openapi.json`)).json()), canonical(baseline));
checked("OpenAPI identical to baseline");
for (const origin of ["http://localhost:8080", "http://127.0.0.1:8080", "http://localhost:3001", "http://127.0.0.1:3001", "https://untrusted.invalid"]) {
  const preflight = await fetch(`${api}/inventory/items`, { method: "OPTIONS", headers: {
    Origin: origin, "Access-Control-Request-Method": "POST",
    "Access-Control-Request-Headers": "authorization,content-type,x-telemetry-context",
  } });
  const allowed = origin !== "https://untrusted.invalid";
  assert.equal(preflight.status, allowed ? 200 : 400);
  assert.equal(preflight.headers.get("access-control-allow-origin"), allowed ? origin : null);
}
checked("CORS permits reviewed local origins and rejects an untrusted origin");
const redirect = await fetch(backoffice, { redirect: "manual" });
assert.equal(redirect.status, 302);
assert.equal(redirect.headers.get("location"), "/next");
checked("Backoffice root redirects to /next without a wrong port");
for (const path of ["/index.html", "/management/", "/next", "/next/incidents", "/next/management/catalogs", "/next/inventory"]) {
  assert.equal((await fetch(backoffice + path)).status, 200);
}
checked("Next.js and legacy entry points return HTTP200");
const privateResponse = await fetch(`${backoffice}/api-core/inventory/items`);
assert.equal(privateResponse.status, 401);
assert.equal(privateResponse.headers.get("cache-control"), "private, no-store");
checked("Proxy rejects anonymous access and never caches it");

const browser = await chromium.launch({ channel: "chrome", headless: true });
try {
  for (const width of [1350, 393, 320]) {
    const page = await browser.newPage({ viewport: { width, height: 900 } });
    page.on("pageerror", error => results.pageErrors.push(error.message));
    await page.goto(website, { waitUntil: "networkidle" });
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    const incidents = page.getByRole("link", { name: "Acceder a incidencias" });
    const management = page.getByRole("link", { name: "Acceder a Management" });
    assert.equal(await incidents.getAttribute("href"), `${backoffice}/next/incidents`);
    assert.equal(await management.getAttribute("href"), `${backoffice}/next/management/catalogs`);
    for (const img of await page.locator("img").all()) {
      assert(await img.evaluate(node => node.complete && node.naturalWidth > 0));
    }
    await page.keyboard.press("Tab");
    assert.match(await page.locator(":focus").innerText(), /Saltar al contenido/);
    await page.keyboard.press("Enter");
    assert.equal(new URL(page.url()).hash, "#contenido");
    const screenshot = join(output, `website-${width}.png`);
    await page.screenshot({ path: screenshot, fullPage: true });
    results.screenshots.push(screenshot);
    await incidents.click();
    assert.equal(page.url(), `${backoffice}/next/incidents`);
    await page.getByLabel("JWT de desarrollo").waitFor();
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    await page.goto(website);
    await management.click();
    assert.equal(page.url(), `${backoffice}/next/management/catalogs`);
    await page.getByLabel("JWT de desarrollo").waitFor();
    const managementShot = join(output, `management-${width}.png`);
    await page.screenshot({ path: managementShot, fullPage: true });
    results.screenshots.push(managementShot);
    checked(`Website images, links, skip keyboard and reflow at ${width}px`);
    await page.close();
  }
  assert.deepEqual(results.pageErrors, []);
} finally {
  await browser.close();
  await writeFile(join(output, "browser-http-results.json"), JSON.stringify(results, null, 2) + "\n");
}
console.log(`PASS ${results.checks.length} HTTP/browser groups; no uncaught page errors`);
