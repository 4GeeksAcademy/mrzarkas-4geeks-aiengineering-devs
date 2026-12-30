import { beforeEach, expect, test, vi } from "vitest";
import { act, fireEvent, render, screen } from "@testing-library/react";
import { MonthlySupplyReport } from "@/features/reporting/monthly-report";
import { ApiError, request } from "@/lib/api/client";
const state = vi.hoisted(() => ({ session: null as any, disconnect: vi.fn() }));
vi.mock("@/lib/auth/session", () => ({ useSession: () => state }));
vi.mock("@/lib/api/client", async original => ({ ...await original<typeof import("@/lib/api/client")>(), request: vi.fn() }));
const report = {
  month_start: "2027-08-01", clinics: [
    { clinic_id: "synthetic-us", country: "US", total_supply_cost: 30.75, supply_consumption_count: 2, critical_stockout_count: 1, expiry_risk_count: 2, currency: "USD" },
    { clinic_id: "synthetic-uk", country: "UK", total_supply_cost: 7.5, supply_consumption_count: 0, critical_stockout_count: 0, expiry_risk_count: 0, currency: "GBP" },
  ],
};
beforeEach(() => {
  vi.mocked(request).mockReset(); state.disconnect.mockReset();
  state.session = { id: 1, token: "synthetic-memory", signal: new AbortController().signal,
    claims: { role: "direction", area_id: null, clinic_ids: [], jurisdiction_ids: [] } };
});
test("BPP-DASH-002/003: four exact KPIs, returned month, countries and real zero", async () => {
  vi.mocked(request).mockResolvedValue(report);
  render(<MonthlySupplyReport />);
  expect(await screen.findByText("Período publicado (UTC): 2027-08")).toBeVisible();
  for (const name of ["Supply Cost per Clinic", "Supply Consumption Volume", "Critical Stockout Frequency", "Expiry Risk Count"])
    expect(screen.getAllByRole("columnheader", { name })).toHaveLength(2);
  expect(screen.getByRole("heading", { name: "Estados Unidos · USD" })).toBeVisible();
  expect(screen.getByRole("heading", { name: "Reino Unido · GBP" })).toBeVisible();
  expect(screen.getByText("0 eventos")).toBeVisible();
  expect(screen.getByText("0 lotes")).toBeVisible();
  expect(request).toHaveBeenCalledWith("/reporting/monthly-clinic-supply-performance", "synthetic-memory", expect.objectContaining({signal:expect.any(AbortSignal)}));
});
test.each([[404, "No hay un informe publicado"], [503, "El informe está incompleto"], [403, "Acceso denegado"], [422, "Mes inválido"]])(
  "BPP-DASH-004: distinguishes HTTP %i without inventing zero", async (status, text) => {
    vi.mocked(request).mockRejectedValue(new ApiError(status, text));
    render(<MonthlySupplyReport />);
    expect(await screen.findByText(new RegExp(text))).toBeVisible();
    expect(screen.queryByRole("table")).not.toBeInTheDocument();
    expect(screen.getByRole("button",{name:"Reintentar lectura"})).toBeEnabled();
  });
test.each(["admin", "technology", "inventoryAdmin"]) ("BPP-SEC-002: %s cannot request monthly data", role => {
  state.session.claims.role = role; render(<MonthlySupplyReport />);
  expect(screen.getByRole("alert")).toHaveTextContent("Tu perfil no dispone");
  expect(request).not.toHaveBeenCalled();
});
test.each([{month_start:"2027-08-01",clinics:[null]}, null])("BPP-DASH-004: empty and malformed report %j remain distinct", async malformed => {
  vi.mocked(request).mockResolvedValue({month_start:"2027-08-01",clinics:[]});
  const view = render(<MonthlySupplyReport />);
  expect(await screen.findByText("No hay clínicas en este informe.")).toBeVisible();
  vi.mocked(request).mockResolvedValue(malformed);
  fireEvent.change(screen.getByLabelText("Mes del informe"), {target:{value:"2027-07"}});
  expect(await screen.findByRole("alert")).toHaveTextContent("respuesta del informe no es válida");
  expect(view.container.querySelector("table")).toBeNull();
});
test("BPP-DASH-003/004: discards obsolete months and disconnected sessions", async () => {
  let resolveFirst:(v:any)=>void = () => {};
  let resolveSecond:(v:any)=>void = () => {};
  vi.mocked(request).mockImplementationOnce(() => new Promise(resolve => {resolveFirst=resolve;}));
  vi.mocked(request).mockImplementationOnce(() => new Promise(resolve => {resolveSecond=resolve;}));
  const view = render(<MonthlySupplyReport />);
  expect(screen.getByText("Cargando…")).toBeVisible();
  fireEvent.change(screen.getByLabelText("Mes del informe"), {target:{value:"2027-07"}});
  await act(async()=>resolveFirst(report));
  expect(screen.queryByText("Período publicado (UTC): 2027-08")).not.toBeInTheDocument();
  expect(vi.mocked(request).mock.calls[0][2]?.signal?.aborted).toBe(true);
  state.session = null; view.rerender(<MonthlySupplyReport />);
  await act(async()=>resolveSecond({...report,month_start:"2027-07-01"}));
  expect(screen.queryByRole("table")).not.toBeInTheDocument();
});
test("BPP-SEC-002: compliance uses the same authenticated read", async () => {
  state.session.claims.role="compliance"; vi.mocked(request).mockResolvedValue(report);
  render(<MonthlySupplyReport />); expect(await screen.findByRole("heading",{name:"Estados Unidos · USD"})).toBeVisible();
});
