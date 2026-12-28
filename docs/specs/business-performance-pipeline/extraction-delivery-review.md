# Revisión de entrega — extracción y staging sintético

## Tarea y referencia

2026-12-17. «continua» respondió al siguiente paso concreto de extracción/staging
tras el manifiesto. Alcance en extraction-staging-plan.md; revisión read-only según
validate-delivery. El expediente se conserva conforme al encargo SDD original.
Rama `fix/telemetry-reconciliation-and-remediation`, base6328b4a; sin commits nuevos.

## Archivos inspeccionados

CONTEXT/AGENTS y Memory Bank obligatorio/conventions/índice; Rules01/02/03/04/05/
07/08/09, skill validate-delivery, README raíz/services/pipelines/API. Diseño
PIPELINE_DESIGN, plan/tasks, contrato/manifiesto, política ratificada. Nuevos
reporting init/models/extraction/README bilingües, migración0020 y tests completos;
extensión opcional source_closure, registro app.db.models, runner QA. Diff staged
vacío, cambios previos y archivos nuevos inspeccionados; lista exhaustiva en
telemetry-remediation/changed-files.json y guard incremental de hashes de la sesión.

## Criterios del incremento

| ID | Estado | Verificación/evidencia |
|---|---|---|
| 1 Mismo snapshot | PASS | Test concurrente:fuentes ingresan durante la lectura, primer cierre/staging0; segunda ejecución4, sin mezclar versiones |
| 2 Gate de cierre | PASS | Cobertura ausente/pending ->Incomplete/0entradas; mismoUUID conserva bloqueo; nuevoUUID tras entrega Extracted4 |
| 3 UUID/restart/carreras | PASS | US/UK:dos callers mismoUUID ->mismoresultado/4entradas; pool cerrado/resume; control incompatible produce conflicto; generación nueva no sustituye anterior |
| 4 Atomicidad/ACK | PASS | Fallo tras INSERT entradas revierte corrida/manifiesto/staging; ACK perdido tras commit real conserva4 y resume sin duplicar |
| 5 Seguridad/Decimal/mes | PASS |21.25USD/GBP exacto como string, cuatro tipos, payload normalized sin actor/motivo/rawtags; esquema/fecha/país/hash verificados al recuperar |
| 6 Comparación | PASS | Nuevas entradas detectadas en PostgreSQL; comparación pura golden de snapshots verificados detecta coste cambiado, eliminación y meses viejo/nuevo; Incomplete/crossscope rechaza |
| 7 Regresión/arquitectura | PASS |915tests/0skips, upgrades fresh/repeated/roundtrip vacío0020; fuente intacta, imports normales dentro app, migraciones previas/uis/briefing originales porhash, diffcheck/AST/JSON |

La comparación golden no demuestra ni autoriza modificar Inventory. Una revisión
de telemetría que contradiga su fuente inmutable bloquea el cierre; no hay repair
ni backfill automático. La extracción no es transformación/publicación de KPI.

## Matriz validate-delivery

| ID | Estado | Evidencia |
|---|---|---|
| AC-01 | PASS | Lecturas obligatorias ordenadas al iniciar esta continuación, índices y docs pertinentes |
| AC-02 | PASS | Cuatro fuentes aprobadas, países/monedas separados, calendario sintético ratificado y sin PHI |
| AC-03 | PASS | Adaptador IO en la API central instalada; orquestador data/pipelines futuro, sin microservicio/hacks |
| AC-04 | PASS | Rules intactas; README bilingües; sin gestor/dependencia nuevos |
| AC-05 | PASS | Continuación expresa del staging: nueva0020/IO/auxiliares y pruebas aisladas; ninguna migración previa/auth/grant/env/CI/MemoryBank/Rule alterada |
| AC-06 | PASS | Datos de suministros ficticios; whitelist/errorfijo; no datos sanitarios ni secrets; guard hashes de originales |
| AC-07 | PASS | Última regresión915PASS/0skips43.15s y migraciones; fallo anterior de fixture corregido sin desactivar controles y conservado |
| AC-08 | PASS | Siete criterios anteriores con alcance y límites explícitos |
| AC-09 | PASS | Diff propio del plan; preexistentes conservados; staging Git vacío |
| AC-10 | PASS | XML/código/plan/registro de continuación; no atribuir aprobación real a Claire |

## Comandos y resultados

- `run_validation.py <state-vacío1> --extraction`: PASS,exit0,7tests/0skips2.39s.
  Versión inicial de la suite enfocada, anterior al caso golden adicional.
- `run_validation.py <state-vacío2> --full`: FAIL,exit1,914PASS/1FAIL37.43s;
  fixture nueva intentó UPDATE del histórico Inventory y su trigger lo rechazó.
  XML conservado como extraction-initial-regression.xml. Ningún trigger desactivado.
- Corrección: caso de comparación pura de snapshots verificados para cambios/
  desplazamiento; conservar pruebas reales de extracción/entradas y protección
  de fuente. No se elimina el criterio ni se simula éxito de un UPDATE rechazado.
- `run_validation.py <state-vacío3> --full`: PASS,exit0,915tests/0skips43.15s.
  Incluye ocho casos actuales de extracción. XML business-final-tests.xml.
- AST/JSON, hash del perfil aprobado y originales, guard de migraciones previas/
  frontend/briefing, `git diff --check`: PASS; staging vacío.
- UI/build/audit no reejecutados: no cambios de frontend/dependencias este incremento.

Los tres states apuntan sólo a contenedores tmpfs etiquetados QA, sin volúmenes
existentes. No se publican URLs de conexión/credenciales ni se leen .env.
Contenedores detenidos al concluir pruebas.

## Riesgos y siguiente incremento

No destino mensual/transformación/staging de salidas/publicación, watermark,
leases/fencing, backfill automático, Prefect, endpoints o grants. Status Extracted
es checkpoint, nunca Completed ni publicación. Scopecontrols son fixtures explícitas,
no cobertura real de12clínicas; snapshot materializado, límites de escala y revisión
real de retención/acceso internacional/Claire pendientes. Append-only de reporting
es semántica de aplicación; Inventory mantiene su protección de BD.

Siguiente: funciones puras de los cuatro KPI con golden fixtures y OutputRef;
después staging de salidas y publicación atómica con fencing. Sin commits/push/PR/
despliegue por esta revisión.

## Estado final

**PASS** para extracción/staging interno sintético. BPP completo, uso real, piloto
y producción permanecen pendientes; ningún avance parcial se presenta como ETL final.
