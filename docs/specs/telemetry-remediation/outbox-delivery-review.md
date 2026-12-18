# Revisión del outbox transaccional — 2026-12-17

## 1. Task

Continuar el siguiente paso solicitado: capturar eventos con la transacción del
movimiento, publicar/reintentar y verificar rollback/reinicio/concurrencia/regiones.
Usuario: «contninua», respuesta al paso concreto descrito. Alcance registrado antes
 de código en outbox-plan.md: entradas/salidas y activaciones de umbral, únicamente
captura sintética habilitada. Skillvalidate-delivery leída explícitamente; revisión
no modifica código. Informe guardado como entregable documental autorizado.

## 2. Change reference

Rama fix/telemetry-reconciliation-and-remediation, base6328b4a. Sin commits/staging,
push/PR/despliegue. Cambiosprevios conservados; briefinghumano no rastreado e intacto.

## 3. Files inspected

CONTEXT,AGENTS,MemoryBank obligatorios, índices/conventions, Rules01/07/09/02/03/08,
README raíz/API/Inventory/QA, código y diff router/thresholds/main/supply_producer,
modelos/migración0017, supply_outbox/supply_facts, pruebas nuevas y mocks adaptados,
QA de migración/reinicio/Chrome, XML/JSON/logs y manifiesto completo de nuevos archivos.
No se confundió gitdiff con inventario de archivos no rastreados. API central y
backoffice existentes; no nuevo servicio/árbol de aplicaciones.

## 4. Acceptance matrix

| ID | Estado | Método / evidencia |
|---|---|---|
| AC-01 | PASS | Fuentes obligatorias leídas en orden; índices/Rules/README y Git consultados |
| AC-02 | PASS | Hechos de suministros sintéticos con fuentes autorizadas; noPHI, no aprobación clínica/Parte2 inferida |
| AC-03 | PASS | Módulo y lifecycle en API existente; nueva tabla auxiliar, sin cambio de8columnas/3índices de telemetry_events |
| AC-04 | PASS | Python/uv, sin dependencias nuevas, README bilingües, contexto/Rules/MemoryBank intactos |
| AC-05 | PASS | Solicitud de continuar el paso concreto de almacenamiento/reintentos; nueva0017, ninguna migraciónprevia editada; protegidos extra sin cambios |
| AC-06 | PASS | Diff/artefactos/patrones de secretos sin hallazgos; sólo referenciasorganizativas sintéticas y estado privado fuera del repo |
| AC-07 | PASS |877backend/118enfocadas,0fallos/skips; reinicio real, Chrome/SQL y upgrade poblado pasan |
| AC-08 | PASS | Atomicidad, ACKdurable, reintento/identidad, concurrencia y región; alcance parcial y estadossin garantía explícitos |
| AC-09 | PASS | Cambios de telemetría/Inventory/lifecycle/tests/QA/docs dentro del paso solicitado; sin endpoint ni contratoDTO nuevo |
| AC-10 | PASS | XML, outbox-live-restart.json, browser-results, legacy-upgrade, checks y hashes originales |

| Criterio del paso | Estado | Evidencia |
|---|---|---|
| Movimiento/outbox se confirman o revierten juntos | PASS | Faultoutbox/threshold víaHTTP503, saldo10 y unmovimiento previo conservados |
| Entrega sólo tras ACKdurable | PASS | Storefailure y ACKperdido trasCOMMIT dejan pendiente; ledger y reintento no duplican |
| Dospublicadores concurrentes | PASS | SKIPLOCKED, treshechos/ledgerexactos; seiscasosUS/UK |
| Reinicio real recupera sin repetir negocio | PASS | Primerproceso2pendientes/0capturas; nuevoproceso2entregados/2capturas, mismos2movimientos/saldo4 |
| Recuperación sin señal ni productorlegacy | PASS | Lifecycle test start(None), cola/actororiginal no necesarios |
| Regiones, conflicto y nulos antiguos | PASS | US/UK, filtropaís, conflicto retenido; upgrade0015->0017 no fabricaoutbox |
| Caducidad/rechazo y globalParte2 | PENDING fuera del alcance | No denominadordurable ni schedulernuevo; UNPROVEN/calendario/gobernanza |

## 5. Validation commands

- `python3 docs/specs/telemetry-remediation/qa/run_validation.py <private-state>`:
  PASS salida0; freshhead0017, repeat y rollback sólo tablasvacías,106pruebas en ese momento.
- Mismo runner `--prepared --full`: PASS salida0,877pruebas/0skips24.33s;
  business-final-tests.xml. Corrige fixtures de mocks/observeroptional sin quitar tests.
- Mismo runner `--prepared` final: PASS salida0,118pruebas/0skips5.84s;
  business-focused-tests.xml. Incluye recuperación sin productorlegacy.
- `HC_VALIDATION_NODE_MODULES=<clean-frozen-modules> python3 qa/live_validation.py
  <private-state> --outbox-restart --browser --coverage`: PASS salida0; nuevoAPIreal,
  Chrome1test12.3s,20eventos y cinco canónicosSQL; outbox-live-tests.txt/restart.json.
- `python3 qa/verify_legacy_upgrade.py <private-state>`: PASS salida0;
 0015->0017repetido, unmovimiento/cantidad5, camposNULL youtboxvacío.
- `git diff --check`, AST/JSON/fences/hashesoriginales/definicioneslegacy/patrones:
  PASS; outbox-delivery-checks.json. Sin datos reales ni volumen compartido.

Los aliases qa de los dos últimos comandos corresponden al directorio
 docs/specs/telemetry-remediation/qa. No se repitieron pruebasfrontendunitarias/build
por cambios exclusivamentebackend/QA; su actualización anterior tiene evidencia separada.

## 6. Risks

Garantía acotada a captura habilitada en development/test y paísconfigurado. No aplica
 a datos históricos ni conviertePOST de negocio enidempotente. Incidencias de storage
al capturar devuelven503/rollback; fallo trasconfirmación conserva pendiente/reintenta.
Conflictos no se borran ni sobrescriben: quedan pendientes con código fijo y backoff.
Payload se conserva por código; no se introdujo purga/retención ejecutable aprobada.
Caducidad/rechazo siguenbest-effort; calendario/reapertura/gobernanza reales pendientes.
No se afirma globalcompletitud, producción ni certificación HIPAA/UKGDPR.

## 7. Corrective recommendations

Definir cobertura durable de observacionescaducidad e intentosrechazados y cerrar
calendario/gobernanza antes deParte2. No aplicar migraciones a estado compartido sin
su autorización específica. Ningún cambio de entorno/commit/publicación incluido.

## 8. Final status

**PASS** para el incremento sintético solicitado y revisado. No marca terminados
los requisitos independientes de negocio, captura global, operación real o pipeline.
