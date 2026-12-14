import fs from 'node:fs';
import {createHash} from 'node:crypto';
import path from 'node:path';
import os from 'node:os';
import {fileURLToPath,pathToFileURL} from 'node:url';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../../../..');
const {chromium,request,expect}=await import(pathToFileURL(root+'/uis/backoffice/node_modules/@playwright/test/index.mjs').href);
const state=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
const api=`http://127.0.0.1:${state.e2e_api_port}`;
const ui=`http://127.0.0.1:${state.e2e_ui_port}`;
const tokens=[];
const client=await request.newContext();
let browser;
try {
  for(const url of [api+'/health',ui+'/next/inventory/stock']) {
    const response=await client.get(url);expect(response.status()).toBe(200);
  }
  for(const name of ['runtime.js','telemetry-service.js','context.js','transport.js','validation.js','event-contract.json']) {
    const response=await client.get(ui+'/next/telemetry/'+name);expect(response.status()).toBe(200);
    const hash=value=>createHash('sha256').update(value).digest('hex');
    expect(hash(await response.body())).toBe(hash(fs.readFileSync(root+'/uis/backoffice/operational-incidents/telemetry/'+name)));
  }
  async function issue(role,clinic_ids=[]) {
    const response=await client.post(api+'/auth/tokens',{data:{actor_id:'00000000-0000-4000-8000-000000000456',role,clinic_ids}});
    expect(response.status()).toBe(201);
    const token=(await response.json()).access_token;tokens.push(token);return token;
  }
  const admin=await issue('admin');
  const references=await client.get(api+'/management/reference-data/clinics?limit=100',{headers:{Authorization:'Bearer '+admin}});
  expect(references.status()).toBe(200);
  const clinic=(await references.json()).items.find(v=>v.key==='dev-us-clinic-01').id;
  const manager=await issue('inventoryManager',[clinic]);
  const catalog=await issue('inventoryAdmin');
  const title='Synthetic telemetry storage '+Date.now();
  const created=await client.post(api+'/inventory/items',{headers:{Authorization:'Bearer '+catalog},data:{title,product_code:'SYN-STORAGE-'+Date.now(),unit:'piece'}});
  expect(created.status()).toBe(201);const item=(await created.json()).id;
  expect((await client.post(`${api}/inventory/items/${item}/clinics/${clinic}/configuration`,{headers:{Authorization:'Bearer '+manager},data:{reorder_point:2}})).status()).toBe(200);
  browser=await chromium.launch({channel:'chrome',headless:true});
  const context=await browser.newContext({viewport:{width:1350,height:900}});
  const page=await context.newPage();
  const receipts=[];
  page.on('response',async response=>{
    if(new URL(response.url()).pathname!='/telemetry/events'||response.request().method()!=='POST')return;
    const raw=response.request().postDataJSON();
    receipts.push({status:response.status(),received:(await response.json()).received,events:raw.events.map(e=>({eventId:e.eventId,event_type:e.event_type})),headersPresent:!!response.request().headers().authorization&&!!response.request().headers()['x-telemetry-context']});
  });
  await page.goto(ui+'/next/inventory/stock');
  await page.getByLabel('JWT de desarrollo').fill(manager);
  await page.getByRole('button',{name:'Conectar',exact:true}).click();
  await expect(page.getByRole('link',{name:title,exact:true})).toBeVisible();
  await page.getByRole('link',{name:title,exact:true}).click();
  await expect(page.getByRole('heading',{name:'Registrar entrada o salida'})).toBeVisible();
  const movementStatuses=[];
  for(const [kind,quantity] of [['in','5'],['out','1']]) {
    await page.getByLabel('Movimiento',{exact:true}).selectOption(kind);
    await page.getByLabel('Cantidad',{exact:true}).fill(quantity);
    await page.getByRole('button',{name:'Registrar entrada o salida',exact:true}).click();
    const pending=page.waitForResponse(r=>r.url().endsWith('/inventory/movements')&&r.request().method()==='POST');
    await page.getByRole('button',{name:'Confirmar',exact:true}).click();
    const response=await pending;expect(response.status()).toBe(201);movementStatuses.push(response.status());
    await expect(page.getByText(/Confirmación API:/)).toBeVisible();
  }
  await page.getByRole('button',{name:'Desconectar',exact:true}).click();
  const technology=await issue('technology');
  await page.goto(ui+'/index.html#/incidents');
  await page.locator('#apiUrl').fill(ui+'/api-core');
  await page.getByLabel('JWT de desarrollo').fill(technology);
  await page.getByRole('button',{name:'Conectar',exact:true}).click();
  await expect.poll(()=>receipts.some(r=>r.events.some(e=>e.event_type==='navigation_viewed')),{timeout:25000}).toBe(true);
  expect(receipts.every(r=>r.status===200&&r.received===r.events.length&&r.headersPresent)).toBe(true);
  const result={itemId:item,browser:'Chrome headless',frontend:'existing Next.js container;6 telemetry assets SHA256 identical',movementStatuses,receipts,storage:'pending independent PostgreSQL observation'};
  fs.writeFileSync(path.join(os.tmpdir(),'hc-telemetry-storage-e2e-result.json'),JSON.stringify(result,null,2));
  console.log(JSON.stringify({browser:result.browser,movementStatuses,technicalHTTP:receipts.map(r=>({status:r.status,received:r.received,event_types:r.events.map(e=>e.event_type),headersPresent:r.headersPresent})),frontendAssets:'6 identical',secretsLogged:false}));
} catch(error) {
  let message=String(error.stack??error);for(const token of tokens)message=message.replaceAll(token,'[REDACTED]');console.error(message);process.exitCode=1;
} finally {await browser?.close();await client.dispose();}
