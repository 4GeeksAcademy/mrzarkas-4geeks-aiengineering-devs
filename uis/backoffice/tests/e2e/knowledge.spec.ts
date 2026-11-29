import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

// Browser presentation fixture only; API authorization is tested separately.
const bearer = `synthetic.${Buffer.from(JSON.stringify({role:"admin"})).toString("base64url")}.invalid`;
test("knowledge is accessible, inert, ephemeral and sends only one POST", async ({page}) => {
  await page.route("**/next/api-core/management/catalogs?*", r=>r.fulfill({json:{items:[],total:0}}));
  let calls=0;
  await page.route("**/next/api-core/knowledge/query", async r=>{
    calls++;
    expect(r.request().method()).toBe("POST");
    expect(Object.keys(r.request().postDataJSON())).toEqual(["question"]);
    await r.fulfill({json:{answer:"Respuesta educativa. <script>window.unsafe=true</script>\nFuentes: Política de Citas."}});
  });
  await page.goto("/next/knowledge");
  await page.getByLabel("JWT de desarrollo").fill(bearer);
  await page.getByRole("button",{name:"Conectar",exact:true}).click();
  await expect(page.getByLabel("Pregunta")).toBeVisible();
  await page.getByLabel("Pregunta").fill("¿Cuál es la política de cancelación de citas?");
  await page.getByRole("button",{name:"Consultar",exact:true}).focus();
  await page.keyboard.press("Enter");
  await expect(page.getByRole("region",{name:"Respuesta"})).toContainText("<script>");
  expect(calls).toBe(1);
  expect(await page.evaluate(()=> (window as unknown as {unsafe?:boolean}).unsafe)).toBeUndefined();
  for(const width of [320,393,768,1350]){
    await page.setViewportSize({width,height:900});
    expect((await new AxeBuilder({page}).withTags(["wcag2a","wcag2aa","wcag21aa","wcag22aa"]).analyze()).violations.map(v=>v.id)).toEqual([]);
    expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
  }
  expect(await page.evaluate(()=>({local:localStorage.length,session:sessionStorage.length,cookies:document.cookie}))).toEqual({local:0,session:0,cookies:""});
  await page.getByRole("button",{name:"Desconectar"}).click();
  await expect(page.getByRole("region",{name:"Respuesta"})).toHaveCount(0);
  await page.getByLabel("JWT de desarrollo").fill(bearer);
  await page.getByRole("button",{name:"Conectar",exact:true}).click();
  await expect(page.getByLabel("Pregunta")).toHaveValue("");
  await page.reload();
  await expect(page.getByLabel("JWT de desarrollo")).toBeVisible();
  await expect(page.getByRole("region",{name:"Respuesta"})).toHaveCount(0);
});
