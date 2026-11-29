import { test, expect } from "@playwright/test";
import { writeFileSync } from "node:fs";

// Explicit opt-in: one educational embedding + generation, never default CI.
test("configured local stack answers an educational query through the real UI", async ({ page, request }) => {
  test.skip(process.env.HC_KNOWLEDGE_LIVE !== "1", "Real model calls require explicit educational opt-in");
  const api = process.env.BACKOFFICE_TEST_API ?? "http://127.0.0.1:8080";
  const issued = await request.post(`${api}/auth/tokens`, {
    data: { actor_id: "00000000-0000-4000-8000-000000000123", role: "admin" },
  });
  expect(issued.status()).toBe(201);
  const bearer = (await issued.json()).access_token as string;
  await page.goto("/next/knowledge");
  await page.getByLabel("JWT de desarrollo").fill(bearer);
  await page.getByRole("button", { name: "Conectar", exact: true }).click();
  await expect(page.getByLabel("Pregunta")).toBeVisible();
  await page.getByLabel("Pregunta").fill("¿Aceptan Medicaid en Georgia?");
  const start = Date.now();
  const pending = page.waitForResponse(r => r.url().endsWith("/next/api-core/knowledge/query") && r.request().method() === "POST");
  await page.getByRole("button", { name: "Consultar", exact: true }).click();
  const response = await pending;
  expect(response.status()).toBe(200);
  expect(response.headers()["cache-control"]).toContain("no-store");
  const result = await response.json();
  expect(Object.keys(result)).toEqual(["answer"]);
  expect(result.answer).toContain("Georgia");
  expect(result.answer).toContain("Fuentes:");
  await expect(page.getByRole("region", { name: "Respuesta" })).toContainText(result.answer);
  expect(await page.evaluate(() => ({ local: localStorage.length, session: sessionStorage.length, cookies: document.cookie }))).toEqual({ local: 0, session: 0, cookies: "" });
  const evidence = process.env.HC_KNOWLEDGE_LIVE_EVIDENCE;
  if (evidence?.startsWith("/private/tmp/")) {
    writeFileSync(evidence, JSON.stringify({ usage_scope: "educational", case_id: "E01", transport: "Chrome -> Nginx -> Next proxy -> FastAPI -> Qdrant and configured models", status: response.status(), seconds: (Date.now() - start) / 1000, answer: result.answer, persistent_browser_storage: false }, null, 2) + "\n");
  }
  await page.getByRole("button", { name: "Desconectar" }).click();
  await expect(page.getByRole("region", { name: "Respuesta" })).toHaveCount(0);
});
