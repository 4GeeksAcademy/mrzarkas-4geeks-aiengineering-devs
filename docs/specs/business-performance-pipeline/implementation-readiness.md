# Estado vigente — Business Performance Pipeline

## Estado vigente de Parte3

**Parte3 implementada y validada en local para el perfil sintético ratificado:**
tres subflows reales con tasks existentes, recuperación/cancelación y pack mensual
Markdown desde publicaciones completas. Contratos/KPI/monedas deParte2 conservados.
Suite final1.028 PASS/0skips; enfocada22 PASS; diez casos nuevos como subconjunto del
full. [Revisión Parte3](part3-delivery-review.md) y [pack sintético](part3-board-pack-example.md).

Los estados anteriores deParte3 preparada/pendiente son historia. Push/PR conjunta
conParte2 al final, sin fusión ni despliegue automáticos. Gobernanza/aceptación
docente/producción separadas. Sin dashboard/UI o dependencias nuevas.

**Parte2 cerrada técnicamente en local para el perfil sintético ratificado. Parte3
preparada, no implementada.** No equivale a aceptación docente, commit/push/PR,
piloto o producción. Calendario soportado:2027.

## Git y alcance

Rama feature/business-performance-pipeline-design, baseline b5d0fd3, con main576801f
integrado. Reporting está registrado en cuatro commits de código; la documentación
se incorpora en el commit que contiene esta actualización. Push/PR pendientes.

[Revisión](part2-delivery-review.md) · [Matriz](part2-acceptance-matrix.md) ·
[Candidato](part2-git-preparation.md) · [Parte3](part3-preparation.md).

## Capacidad verificada

| Componente | Implementación / evidencia |
|---|---|
| Fuentes | Productores/outbox/scanner en main; cuatro tipos de suministros |
| Cierre/extracción | source_closure/0019 y extraction/0020; cobertura explícita, snapshot RO/RR y staging inmutable |
| Transformación | metrics/transformation/0021; cuatro KPI, Decimal, episodios/lotes distintos y hash determinista |
| Publicación | publication/0022/0024; diez columnas activas, linaje separado, archivo conservado, upsert/marker atómicos |
| API/worker | router/service/jobs/0023; tres rutas normativas+polling,202 durable, roles/scopes y retry |
| Correcciones | Revisiones por hash ratificadas, coste/mes/clínica, ambos grupos y backfill; origen intacto |
| Orquestación | Prefect local, tres tasks UUID-only; calendario2027, dos meses de reapertura y recuperación |
| Operación | liveness/observability/0025; heartbeat durable, CAS, correlación Prefect, diagnóstico y cancelación |
| Aceptación | T16:12criterios/12escenarios; T17:revisión técnica/candidato; T18:Parte3 preparada |

El reporte técnico /telemetry/report y analysis.py se conservan. Reporting vive
 en services/central-api/app/reporting para mantener la API central. Sin otro ETL
ni despliegue compartido.

## Evidencia vigente

[part2-full-tests.xml](part2-full-tests.xml): **1.018 pruebas, cero fallos/errores/
skips**,125,72s, checkout/PostgreSQL tmpfs nuevos y sintéticos. La enfocada del
cierre registra4 PASS; no sustituye la completa. El mapa JSON relaciona cada
criterio/escenario con casos reales del XML. OpenAPI completo:54operaciones,
cuatro rutas reporting y contratos anteriores preservados.

La aceptación incluye red sintética12(9US/3UK), backlog de dos meses, días
equivalentes, gap de capturas y polling cancelado. E1:1412/847 son claves de entrada
staged, no1412filas de clínicas. E2:Parte1documental y Parte2aditiva son alcances
distintos. E3:histogramas son QA, sin detector ni SLA de latencia. Revisiones sin
void/refund/FX. Ver disposiciones explícitas en la matriz.

## Historia conservada

Las suites915/983/990/1000/1009/1014 y revisiones de incrementos permanecen como
historia. Algunos XML contienen fallos iniciales y no se reetiquetan PASS:
extraction-initial-regression, orchestration-guards-initial, orchestration-initial,
transformation-initial/transformation-tests, retry-backfill-first-full,
schema-revisions-initial-full y liveness-initial-full. La suite final actual es
la referencia de aceptación; los originales permiten auditar las correcciones.

La reconciliación anterior describía T08/T13/T14 parciales y evidencia983/990;
esos estados fueron superados por los incrementos y la matriz final. Este documento
sustituye su exposición histórica para mostrar el estado vigente; las revisiones
originales permanecen en el expediente. Memory Bank/Rules/briefing intactos.

## Lo que sigue

- Git: commits expresamente autorizados y creados; publicación push/PR pendiente.
  Reporting todavía no está integrado en main.
- Parte3: tres subflows reutilizando IO/cálculo/UUID y pruebas antes/después;
  preparar pack con el GET existente. No hay subflows ni UI nueva.
- Aceptación docente separada, incluida interpretación de equivalencias.
- Uso real: calendarios fuera de2027/corporativos, cobertura de clínicas reales,
  Claire/gobernanza, identidades, retención, deployment/Cloud y SLA. No son
  capacidades entregadas ni autorización clínica/producción.

Ninguna base compartida fue migrada. Las nuevas0019–0025 se validaron en QA;
migraciones anteriores y volúmenes del usuario permanecen intactos.

## Commits locales

- 46931ae02e — feat(reporting): add source closure and reporting storage
- 4916456e68 — feat(reporting): implement metrics publication and backfill
- 97285d9bc7 — feat(reporting): expose monthly API and durable worker
- 52d930141f — feat(reporting): add local Prefect orchestration and diagnostics

La entrega documental es el quinto commit, que contiene esta actualización.
La instrucción «haz los commits» no se amplía a push o fusión con main.

## Entrega conjunta preparada

La Parte3 tiene dos commits de código y el commit documental que contiene esta
revisión. El usuario pidió una sola PR Parte2/Parte3 al final. La validación
completa1028, contratos congelados y ambos hitos se incluyen en la revisión;
no se autoriza fusión ni despliegue automático.
