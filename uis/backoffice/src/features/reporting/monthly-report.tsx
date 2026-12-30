"use client";
import { useState } from "react";
import { useQuery } from "@/hooks/use-query";
import { useSession } from "@/lib/auth/session";
import type { Schema } from "@/lib/api/types";
import { Alert, Button, DataTable, Input, LoadingState, PageHeader } from "@/components/ui";

type MonthlyReport = Schema<"MonthlyReport">;
type Clinic = MonthlyReport["clinics"][number];
const endpoint = "/reporting/monthly-clinic-supply-performance";

function validReport(value: MonthlyReport): boolean {
  return !!value && /^\d{4}-(0[1-9]|1[0-2])-01$/.test(value.month_start) && Array.isArray(value.clinics)
    && value.clinics.every(row => !!row && typeof row === "object" && typeof row.clinic_id === "string" && !!row.clinic_id
      && ((row.country === "US" && row.currency === "USD") || (row.country === "UK" && row.currency === "GBP"))
      && typeof row.total_supply_cost === "number" && Number.isFinite(row.total_supply_cost) && row.total_supply_cost >= 0
      && [row.supply_consumption_count, row.critical_stockout_count, row.expiry_risk_count]
        .every(count => Number.isInteger(count) && count >= 0))
    && new Set(value.clinics.map(row => row.clinic_id)).size === value.clinics.length;
}

export function MonthlySupplyReport() {
  const { session } = useSession();
  const [month, setMonth] = useState("");
  // Presentation only. Signed claims and both-country scope are enforced by the API.
  const allowed = !!session && ["direction", "compliance"].includes(session.claims.role);
  const query = useQuery<MonthlyReport>(allowed
    ? endpoint + (month ? `?month_start=${encodeURIComponent(month + "-01")}` : "") : null);
  const hasData = query.data !== undefined;
  const valid = hasData && validReport(query.data!);
  const errorMessage = query.error?.status === 404
    ? "No hay un informe publicado para este período."
    : query.error?.status === 503
      ? "El informe está incompleto o no está disponible. No se muestran valores estimados."
      : query.error?.message;
  const number = new Intl.NumberFormat("es-ES");
  const columns = [
    { label: "Clínica", cell: (row: Clinic) => row.clinic_id },
    { label: "Supply Cost per Clinic", cell: (row: Clinic) =>
      new Intl.NumberFormat("es-ES", { style: "currency", currency: row.currency, maximumFractionDigits: 6 }).format(row.total_supply_cost) },
    { label: "Supply Consumption Volume", cell: (row: Clinic) => `${number.format(row.supply_consumption_count)} eventos` },
    { label: "Critical Stockout Frequency", cell: (row: Clinic) => `${number.format(row.critical_stockout_count)} episodios` },
    { label: "Expiry Risk Count", cell: (row: Clinic) => `${number.format(row.expiry_risk_count)} lotes` },
  ];
  return <>
    <PageHeader title="Monthly Clinic Supply Performance Report">
      <p>Gasto, consumo y riesgo de suministros por clínica y mes.</p>
    </PageHeader>
    {!allowed ? <Alert error>Tu perfil no dispone del informe mensual de suministros.</Alert> : <>
      <section className="panel">
        <Input type="month" label="Mes del informe" value={month}
          onChange={event => setMonth(event.target.value)}
          hint="Deja el mes vacío para consultar el último informe completo disponible." />
        {month && <Button secondary onClick={() => setMonth("")}>Último informe disponible</Button>}
      </section>
      <section className="panel" aria-busy={query.loading} aria-label="Informe mensual">
        {query.loading && <LoadingState />}
        {query.error && <>
          <Alert error={query.error.status !== 404}>{errorMessage}</Alert>
          <Button secondary onClick={query.refresh}>Reintentar lectura</Button>
        </>}
        {hasData && !valid && <Alert error>La respuesta del informe no es válida. No se muestran valores estimados.</Alert>}
        {valid && query.data && <>
          <p><strong>Período publicado (UTC): {query.data.month_start.slice(0, 7)}</strong></p>
          {!query.data.clinics.length && <Alert>No hay clínicas en este informe.</Alert>}
          {(["US", "UK"] as const).map(country => {
            const rows = query.data!.clinics.filter(row => row.country === country);
            return rows.length ? <section key={country}>
              <h2>{country === "US" ? "Estados Unidos · USD" : "Reino Unido · GBP"}</h2>
              <DataTable rows={rows} columns={columns} rowKey={row => row.clinic_id}
                label={`Suministros ${country} · ${query.data!.month_start.slice(0, 7)}`} />
            </section> : null;
          })}
        </>}
      </section>
    </>}
  </>;
}
