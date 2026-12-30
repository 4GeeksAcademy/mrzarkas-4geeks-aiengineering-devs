import { readFileSync } from "node:fs";
import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
const fixturePath = process.env.HC_REPORTING_QA_FILE;
if (!fixturePath) throw new Error("An isolated synthetic reporting fixture is required");
const fixture = JSON.parse(readFileSync(fixturePath, "utf8")) as {
  tokens: Record<string, string>;
  report: {month_start:string;clinics:{clinic_id:string;country:string;total_supply_cost:number;supply_consumption_count:number;critical_stockout_count:number;expiry_risk_count:number;currency:string}[]};
};
const api = process.env.BACKOFFICE_TEST_API!;
for (const role of ["direction", "compliance"]) {
  test(`BPP-DASH-001/002/SEC-002: ${role} reads 12 persisted clinic reports`, async ({page}) => {
    await page.goto("/next/reporting");
    await page.getByLabel("JWT de desarrollo").fill(fixture.tokens[role]);
    await page.getByRole("button",{name:"Conectar",exact:true}).click();
    await expect(page.getByRole("button",{name:"Desconectar"})).toBeVisible();
    await expect(page.getByRole("link",{name:"Suministros mensuales"})).toHaveAttribute("href","/next/reporting");
    await expect(page.getByText(`Período publicado (UTC): ${fixture.report.month_start.slice(0,7)}`)).toBeVisible();
    await expect(page.getByRole("table")).toHaveCount(2);
    for (const item of fixture.report.clinics) {
      const row=page.getByRole("row").filter({has:page.getByRole("cell",{name:item.clinic_id,exact:true})});
      await expect(row).toHaveCount(1);
      await expect(row).toContainText(`${item.supply_consumption_count} eventos`);
      await expect(row).toContainText(`${item.critical_stockout_count} episodios`);
      await expect(row).toContainText(`${item.expiry_risk_count} lotes`);
      await expect(row).toContainText(new Intl.NumberFormat("es-ES",{style:"currency",currency:item.currency,maximumFractionDigits:6}).format(item.total_supply_cost));
    }
    for (const kpi of ["Supply Cost per Clinic","Supply Consumption Volume","Critical Stockout Frequency","Expiry Risk Count"])
      await expect(page.getByRole("columnheader",{name:kpi})).toHaveCount(2);
    expect((await new AxeBuilder({page}).analyze()).violations).toEqual([]);
    if(role==="direction" && process.env.HC_REPORTING_SCREENSHOT)
      await page.screenshot({path:process.env.HC_REPORTING_SCREENSHOT,fullPage:true});
    await page.getByRole("button",{name:"Desconectar"}).focus();
    await page.keyboard.press("Tab");
    await expect(page.getByLabel("Mes del informe")).toBeFocused();
    await page.getByLabel("Mes del informe").fill("2020-01");
    await expect(page.getByText("No hay un informe publicado para este período.")).toBeVisible();
    await expect(page.getByRole("table")).toHaveCount(0);
  });
}
test("BPP-SEC-002: roles, scopes and missing session retain backend denial",async({request})=>{
  for(const role of ["technology","admin","singleScope"]){
    const response=await request.get(`${api}/reporting/monthly-clinic-supply-performance`,{headers:{Authorization:`Bearer ${fixture.tokens[role]}`}});
    expect(response.status()).toBe(403);
  }
  expect((await request.get(`${api}/reporting/monthly-clinic-supply-performance`)).status()).toBe(401);
});
