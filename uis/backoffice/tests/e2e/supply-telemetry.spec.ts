import { test, expect } from '@playwright/test';
import { writeFileSync } from 'node:fs';
const api = process.env.BACKOFFICE_TEST_API!;

test('Supply fields and five canonical events originate from real backoffice operations', async ({ page, request }) => {
  test.setTimeout(120000);
  // Native Next dev has no Nginx receiver locations. Forward those two exact
  // locations to the real API, preserving request and actual response bytes.
  await page.route(/\/telemetry\/(events|context)$/, async route => {
    const path = new URL(route.request().url()).pathname.endsWith('/events') ? '/telemetry/events' : '/telemetry/context';
    const response = await route.fetch({ url: api + path });
    await route.fulfill({ response });
  });
  async function issue(role: string, clinic_ids: string[] = []) {
    const response = await request.post(`${api}/auth/tokens`, { data: { actor_id: '00000000-0000-4000-8000-000000000456', role, clinic_ids } });
    expect(response.status()).toBe(201);
    return (await response.json()).access_token as string;
  }
  const administrator = await issue('admin');
  const refs = await request.get(`${api}/management/reference-data/clinics?limit=100`, { headers: { Authorization: `Bearer ${administrator}` } });
  const clinic = (await refs.json()).items.find((value: { key: string }) => value.key === 'dev-us-clinic-01').id as string;
  async function connect(token: string, path: string) {
    await page.goto(path);
    // A cold development SSR page can render before React attaches its input
    // handlers; wait for hydration before entering this ephemeral credential.
    await page.waitForFunction(() => Object.keys(document.querySelector('input') ?? {}).some(key => key.startsWith('__reactProps')), null, { timeout: 30000 });
    await page.getByLabel('JWT de desarrollo').fill(token);
    await page.getByRole('button', { name: 'Conectar', exact: true }).click();
    await expect(page.getByRole('button', { name: 'Desconectar', exact: true })).toBeVisible({ timeout: 20000 });
  }
  const receipts: Array<{ received: number; stored: number; rejected: number }> = [];
  const network: Array<{ method: string; endpoint: string; status: number; events: number; event_types: string[]; response: unknown }> = [];
  page.on('response', async response => {
    if (response.url().endsWith('/telemetry/events') && response.request().method() === 'POST') {
      expect(response.status()).toBe(200);
      const result = await response.json();
      receipts.push(result);
      const sent = response.request().postDataJSON() as { events: Array<{ event_type: string }> };
      network.push({ method: 'POST', endpoint: '/telemetry/events', status: response.status(), events: sent.events.length,
        event_types: [...new Set(sent.events.map(event => event.event_type))], response: result });
    }
  });
  const catalog = await issue('inventoryAdmin');
  await connect(catalog, '/next/inventory/items');
  const code = `SYN-BROWSER-${Date.now()}`;
  const expires = new Date(Date.now() + 10 * 86400000).toISOString().slice(0, 10);
  await page.getByLabel('Título', { exact: true }).fill('Synthetic browser supply');
  await page.getByLabel('Código de producto').fill(code);
  await page.getByLabel('Unidad base', { exact: true }).fill('piece');
  await page.getByLabel('Categoría del suministro').selectOption('ppe');
  await page.getByLabel('Fecha de caducidad (opcional)').fill(expires);
  await page.getByLabel(/Gestionar lotes/).check();
  const itemResponse = page.waitForResponse(response => response.url().endsWith('/inventory/items') && response.request().method() === 'POST');
  await page.getByRole('button', { name: 'Crear artículo', exact: true }).click();
  const created = await itemResponse;
  expect(created.status()).toBe(201);
  const item = (await created.json()).id as string;
  await page.getByRole('link', { name: code, exact: true }).click();
  await page.getByLabel('Código de lote').fill(`SYN-LOT-${Date.now()}`);
  await page.getByLabel('Caducidad del lote (opcional)').fill(expires);
  const lotResponse = page.waitForResponse(response => response.url().endsWith('/lots') && response.request().method() === 'POST');
  await page.getByRole('button', { name: 'Crear lote', exact: true }).click();
  const lot = (await (await lotResponse).json()).id as string;
  const manager = await issue('inventoryManager', [clinic]);
  await connect(manager, `/next/inventory/items/${item}?clinic=${clinic}`);
  await page.getByLabel('Punto de reorden obligatorio').fill('3');
  await page.getByRole('button', { name: 'Configurar punto de reorden', exact: true }).click();
  await page.getByRole('dialog').getByRole('button', { name: 'Confirmar', exact: true }).click();
  await expect(page.getByText(/Confirmación API:/).first()).toBeVisible();
  await page.getByLabel('Lote (saldo y operaciones)').selectOption(lot);
  await page.getByRole('button', { name: 'Consultar stock e historial', exact: true }).click();
  await expect(page.getByLabel('Cantidad', { exact: true })).toBeEnabled();
  await page.getByLabel('Cantidad', { exact: true }).fill('10');
  await page.getByLabel('Coste por unidad base').fill('2.125');
  await page.getByLabel('Moneda de la clínica').selectOption('USD');
  const inboundResponse = page.waitForResponse(response => response.url().endsWith('/inventory/movements') && response.request().method() === 'POST');
  await page.getByRole('button', { name: 'Registrar entrada o salida', exact: true }).click();
  await page.getByRole('dialog').getByRole('button', { name: 'Confirmar', exact: true }).click();
  const inbound = await inboundResponse;
  expect(inbound.status()).toBe(201);
  expect(Number((await inbound.json()).total_cost)).toBe(21.25);
  await page.getByLabel('Movimiento', { exact: true }).selectOption('out');
  await page.getByLabel('Cantidad', { exact: true }).fill('9');
  await page.getByLabel('Departamento de consumo').selectOption('general_consultation');
  const outboundResponse = page.waitForResponse(response => response.url().endsWith('/inventory/movements') && response.request().method() === 'POST');
  await page.getByRole('button', { name: 'Registrar entrada o salida', exact: true }).click();
  await page.getByRole('dialog').getByRole('button', { name: 'Confirmar', exact: true }).click();
  expect((await outboundResponse).status()).toBe(201);
  const denied = await request.post(`${api}/inventory/movements`, { headers: { Authorization: `Bearer ${manager}` },
    data: { item_id: item, clinic_id: clinic, lot_id: lot, kind: 'in', quantity: 1, stock: 999 } });
  expect(denied.status()).toBe(422);
  // Real navigation through the reviewed frontend service, not manual event JSON.
  const engineering = await issue('technology');
  await connect(engineering, '/next/incidents');
  for (let index = 0; index < 22; index++) {
    const management = index % 2 === 0;
    await page.getByRole('navigation', { name: 'Navegación principal' }).getByRole('link', { name: management ? 'Catálogos' : 'Incidencias', exact: true }).click();
    await expect(page).toHaveURL(new RegExp(management ? '/management/catalogs$' : '/incidents$'));
    await page.waitForTimeout(100);
  }
  await expect.poll(() => receipts.reduce((sum, value) => sum + value.received, 0), { timeout: 15000 }).toBeGreaterThanOrEqual(20);
  expect(receipts.every(value => value.rejected === 0 && value.received === value.stored)).toBe(true);
  const report = await request.get(`${api}/telemetry/report`, { headers: { Authorization: `Bearer ${engineering}` } });
  expect(report.status()).toBe(200);
  expect((await report.json()).metrics.events_per_day.length).toBeGreaterThan(0);
  expect(await page.evaluate(() => localStorage.length + sessionStorage.length)).toBe(0);
  await page.getByRole('button', { name: 'Desconectar', exact: true }).click();
  if (process.env.HC_ACADEMIC_SCREENSHOTS) writeFileSync(process.env.HC_ACADEMIC_SCREENSHOTS + '/browser-network.json', JSON.stringify({ source: 'Actual Chrome Playwright responses, not a manual DevTools screenshot', network }, null, 2));
  if (process.env.HC_ACADEMIC_SCREENSHOTS) await page.screenshot({
    path: process.env.HC_ACADEMIC_SCREENSHOTS + '/backoffice-after-capture.png', fullPage: true });

  // Finish real forwarded requests before Playwright closes the test context.
  // Waiting preserves failures; do not ignore errors in unfinished callbacks.
  await page.unrouteAll({ behavior: 'wait' });
  if (process.env.HC_SUPPLY_BROWSER_RESULT) writeFileSync(process.env.HC_SUPPLY_BROWSER_RESULT,
    JSON.stringify({ status: 'PASS_BROWSER', item_id: item, lot_id: lot, clinic_id: clinic, receipts, navigation_count: 22 }, null, 2));
});
