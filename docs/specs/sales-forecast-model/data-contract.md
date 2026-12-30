# Contrato del dataset original

Estado: inspeccionado en solo lectura con `python3` y biblioteca estándar (csv, datetime, hashlib, collections), sin instalar dependencias ni entrenar. Fuente funcional: [briefing](../../model-training/healthcore-BRIEFING.es.md). Fuente técnica prioritaria: bytes de `data/raw/healthcore_sales.csv`.

## Identidad e integridad

| Propiedad | Observación |
|---|---|
| Ruta autorizada | data/raw/healthcore_sales.csv |
| SHA-256 | bb4dd5128049d7efdaccac4c3cd1d166b2e1fe56bcaca0bd9a4084b01345be7c |
| Tamaño | 5922 bytes |
| Filas de datos | 120 |
| Granularidad | Un mes y una región consolidada por fila |
| Fecha mínima/máxima | 2016-01-01 / 2025-12-01 |
| Frecuencia | Mensual, primer día, 12 registros por cada año 2016–2025 |
| Regiones observadas | consolidated (120); ninguna fila us/uk |
| Nulos/vacíos | 0 en las cinco columnas |
| Duplicados completos / clave | 0 / 0 |
| Orden | Cronológico ascendente |
| Meses faltantes | 0; calendario de 120 meses completo |
| Copia aportada | docs/model-training/healthcore_sales.csv; bytes idénticos, no fuente del experimento |
| Procedencia | Sintético determinista random_state=42 según briefing, no histórico financiero real verificado |

CSV delimitado por coma, cabecera exacta y valores decimales con punto. Los tipos siguientes son tipos esperados tras parseo, no tipos intrínsecos de CSV. No se altera ni normaliza el fichero fuente.

## Esquema y semántica

| Columna | Tipo esperado | Unidad/dimensión | Regla | Disponibilidad al corte |
|---|---|---|---|---|
| month | datetime mensual | calendario | YYYY-MM-01, no nulo, único en consolidated | Fechas futuras conocidas |
| revenue_usd | float64 finito | USD consolidados mensuales | >0, target consolidated | Histórico sí; futuro no |
| visits_count | int64 | consultas atendidas/mes, total 12 clínicas | Entero positivo en fichero actual; >=0 permitido sólo si contrato futuro ratificado | Mes futuro desconocido; excluir contemporáneo |
| avg_revenue_per_visit_usd | float64 finito | USD/consulta | >0 | Futuro desconocido y ligado al target; excluir contemporáneo |
| region | string | dimensión regional | consolidated observado; us/uk documentados como posibles pero ausentes | Constante conocida, excluir como feature |

No hay clínica, departamento, paciente, país desagregado ni tipo de cambio. USD es unidad consolidada documentada; no reconstruir FX o reparto regional.

## Estadísticas de integridad completa

| Variable | Mínimo | Máximo | Valores <=0 |
|---|---:|---:|---:|
| revenue_usd | 1,962,349.51 | 4,037,366.51 | 0 |
| visits_count | 10,844 | 23,134 | 0 |
| avg_revenue_per_visit_usd | 169.34 | 190.70 | 0 |

Son comprobaciones de integridad, no evidencia para elegir features/hiperparámetros. `revenue_usd` aproximadamente equivale a visitas por ingreso medio; máximo desajuste absoluto observado 92.28 USD, compatible con redondeo de ingreso medio a centavos. No es prueba de identidad causal; refuerza excluir esos valores contemporáneos del forecast.

## Calidad y tratamiento

- Esquema faltante/extra inesperado, tipos no parseables, NaN/inf, fechas inválidas, target nulo/no positivo, duplicados o gaps: error explícito, no drop/imputación silenciosa. Validar toda la integridad permite fijar fechas; no analizar errores/distribución del test para diseñar modelo.
- Numéricos predictores habilitados en una extensión: imputación mediana aprendida sólo training/fold, nunca target. Actualmente calendario no nulo y lags con warm-up explícito eliminan necesidad de imputar observaciones originales.
- Categóricos habilitados: sentinel `missing` y encoder ajustado sólo training, unknown manejado explícitamente. region constante no entra al modelo actual.
- Tiempo o target ausentes: bloquear y pedir corrección del origen; no rellenar test para mejorar métricas. Lags ausentes por historia inicial: warm-up de 12 meses training solamente, sin perder destinos test.
- Extremos: inspeccionar IQR y residuos descriptivos únicamente en training; no borrar picos estacionales válidos. No winsorizar sin regla justificada y congelada en training.
- Scaling: no para RF/XGB. Transformaciones de tendencia opcionales se ajustan exclusivamente por fold.
- Todos los productos se escriben fuera de raw, en memoria/process/eval; checksum antes/después y manifest registran integridad.

## Split por fechas

Training: `[2016-01-01,2024-01-01)`, 96 meses (2016–2023). Test: `[2024-01-01,2026-01-01)`, 24 meses (2024–2025). Última observación conocida en forecast principal 2023-12-01. Verificar rango exacto; si otro archivo cambia fechas, bloquear en lugar de cambiar el split por conveniencia. Warm-up no cambia los ocho años reservados, sólo las filas elegibles para ajuste.

## Patrones y disponibilidad

B§4 describe crecimiento anual 2/6% alternado y estacionalidad Q4 +15–20%, julio/agosto−12–18%. Son **afirmaciones de la fuente**, no patrones cuantificados por esta inspección. La fase EDA verificará tendencia anual y estacionalidad mensual/trimestral sólo en 2016–2023, sin utilizar el test como guía. No codificar el generador ni sus tasas exactas como oráculo de ventas futuras. La disponibilidad conocida comprende fechas y targets anteriores al origen; el buffer de horizonte añade predicciones, nunca ingresos reales de test.
