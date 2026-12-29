# Revisión de entrega — transformación sintética de cuatro KPI

## Tarea y referencia

2026-12-17. «continua» respondió a transformar las entradas en cuatro KPI; alcance
concreto previo en transformation-plan.md. Revisión read-only con validate-delivery;
expediente SDD/evidencia autorizado por el encargo original. Rama
`fix/telemetry-reconciliation-and-remediation`, base6328b4a; ningún commit nuevo.

## Archivos inspeccionados

CONTEXT/AGENTS, Memory Bank obligatorio/conventions/índice, Rules01/02/03/04/05/
07/08/09 y validate-delivery; README raíz/services/pipelines/API/reporting bilingües.
Briefing intacto, diseño/spec, extracción/schemas/controles y política ratificada.
Nuevos metrics/transformation, extensión models, nueva0021, tests completos,
runner QA y expediente. Staged vacío; archivos nuevos revisados además del diff.
Lista exhaustiva en telemetry-remediation/changed-files.json; guard de hashes de
la continuación confirma fuente, telemetría técnica, migraciones previas, frontend,
dependencias y briefing sin cambios.

## Matriz del incremento

| Criterio | Estado | Método y evidencia |
|---|---|---|
| Cuatro KPI/golden | PASS | US30.75USD/UK7.5GBP, consumo2/episodio1/lote1; detalle departamental1+1; artifact transformation-golden-results.json |
| Exactitud/determinismo | PASS | Reorden/duplicados/runId no cambian resultado/hash; valor extremo de fuente+.000001 exacto bajo contexto Decimal9; sin float/redondeo |
| Calidad/identidad | PASS |16casos inválidos:NULL/NaN/float/currency/clinic/department/episode/lot/tipo/periodo/coste/rango/hash/actividad/metadata bloquean; variantes deeventId y lote/producto contradictorio rechazan |
| Cero/reconciliación | PASS | Sólo control cubierto sin actividad genera fila0; hueco bloquea; consumos son eventos, no unidades, detalle sumado igual total |
| Staging/recuperación | PASS | US/UK:race/replay/poolcerrado/nuevageneración; rollback tras INSERT revierte checkpoint/salidas, ACK perdido tras commit real recupera1fila; Incomplete sin salida; hash corrupto y overflow INTEGER rechazan |
| Fuente/arquitectura/regresión | PASS |946tests/0skips y31casos métricas/salida;0021fresh/repeat/emptyroundtrip; IO separado del cálculo puro en paquete instalado, sin fuenteUPDATE ni nuevos endpoints/deps |

## Matriz validate-delivery

| ID | Estado | Evidencia |
|---|---|---|
| AC-01 | PASS | Fuentes obligatorias en orden al inicio y lectura explícita de reglas/documentación |
| AC-02 | PASS | Contrato cuatro KPI del briefing, dos países/monedas separados y cobertura sintética explícita |
| AC-03 | PASS | API existente/paquete app; adaptador IO separado; sin microservicio/hacks; ubicación física futura data/process documentada como packaging posterior |
| AC-04 | PASS | Rules intactas; README bilingües; uv/dependencias sin cambios |
| AC-05 | PASS | Continuación expresa del cálculo/OutputRef: nueva0021, modelos y staging sintéticos; sin modificar migraciones previas/MemoryBank/Rules/env/CI/auth/grants |
| AC-06 | PASS | Sólo suministros ficticios, salidas cerradas sin paciente/actor/rawtags/secrets; errores fijos y hashes de originales |
| AC-07 | PASS | Última regresión946PASS38.91s y23pure0.98s; fallo inicial de representación de fixture corregido y conservado; diffcheck/AST/JSON/hashchecks |
| AC-08 | PASS | Matriz de seis criterios con evidencia de cada comportamiento |
| AC-09 | PASS | Diff sólo dentro del plan, cambios previos preservados y staging Git vacío |
| AC-10 | PASS | XML/código/plan/artefacto y registro de continuación; sin inventar firma real de Claire |

## Comandos/resultados

- `run_validation.py <QA-vacío1> --transformation`: FAIL,exit1,28PASS/1FAIL2.31s.
  Fixture extrema usaba texto no canónico; validación INPUT_INVALID lo rechazó.
  XML conservado como transformation-initial-tests.xml; código de cálculo intacto.
- Fixture corregida con el normalizador real, preservando el caso/contexto9.
- `run_validation.py <QA-preparado1> --prepared --metrics`: PASS,exit0,23tests/0skips0.98s.
- `run_validation.py <QA-vacío2> --full`: PASS,exit0,946tests/0skips38.91s.
  Incluye23casos puros y8PostgreSQL actuales. XML business-final-tests.xml.
- Creación/upgrade repetido/roundtrip downgrade de0021 en bases inicialmente vacías:
  PASS. Downgrade rechaza tablas de transformación pobladas, sin borrar evidencia.
- AST/JSON, hash del contenido aprobado, guard de fuentes/previas/frontend/
  dependencias/briefing, `git diff --check`: PASS; staging vacío.
- Golden artifact calculado conenvfile deshabilitado, DATABASE_URL vacío y sólo
  funciones puras; PASS, sin consultas/pacientes ni publicación.
- UI/build/audit no reejecutados: este incremento no cambia frontend/dependencias.

Los dos contenedores tmpfs se detuvieron tras verificar etiqueta QA/sin volúmenes.
No se publican estados privados con secretos, credenciales o URLs de conexión.

## Riesgos y siguiente incremento

Transformed es checkpoint staged, no Completed/publicación. Falta destino mensual,
publicación atómica/fencing/watermarks, Prefect/endpoints/grants. No certifica12
clínicas reales: controles son fixtures y referencia de calendario sólo2027.
Snapshot se materializa; escala y cobertura operativa real siguen pendientes.
Correcciones/devoluciones fuera del contrato no se reinterpretan; Inventory sigue
inmutable. Retención/acceso internacional y revisión real de Claire no aprobados.

Siguiente: destino mensual/publicación transaccional con fencing y confirmación de
generación; luego orquestación y acceso por endpoints autorizados. Sin commits/
push/PR/despliegue por esta revisión.

## Estado final

**PASS** para cálculo/staging sintético de cuatro KPI. No equivale a completar el
ETL, publicar un board pack ni autorizar uso real/piloto/producción.
