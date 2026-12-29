# Traslado del ETL al directorio exigido por el ejercicio

Autorización: «ejecuta el cambio», tras explicar traslado, imports, CLI,
empaquetado y regresión. Baseline main ebcd8b8. Sin commit/push/PR automático.

## Alcance

Mover14módulos ETL/orquestación y los entry points de registro/consulta a
`data/pipelines/business_performance/src/healthcore_business_performance`.
Conservar HTTP/policies/DTO/modelos en la API y traducir únicamente errores de
transporte. Actualizar imports/tests, Hatch, Docker copy/ignore y README bilingües.
No duplicar ETL ni crear otra API. Sin dependencia externa nueva ni migraciones.

## Aceptación

- R01: única implementación ETL física en data/pipelines, sin wrappers ETL legacy.
- R02: tres rutas + polling delegan a funciones nombradas del paquete;202 durable.
- R03: mismos KPI/Decimal/hashes/marker y recovery; tests existentes completos pasan.
- R04: rueda incluye paquete y CLI funciona sin PYTHONPATH del árbol de fuentes;
  configuración Docker incorpora la ruta; OpenAPI idéntico a baseline.
- R05: sin cambios de contratos/migraciones/auth/fuentes salvo import interno de
  revisiones; briefing/Memory Bank/Rules intactos. Sin datos compartidos tocados.
- R06: documentación vigente identifica ubicación, dependencias y límites.

## Riesgos

El paquete reutiliza contratos/modelos del runtime central; no es distribuible
como servicio independiente. Se controla el ciclo de imports, la inclusión en
wheel/editable y procesos de migraciones/pruebas. HistóricosXML/hashes permanecen
inmutables y no se presentan como validación del nuevo código.
