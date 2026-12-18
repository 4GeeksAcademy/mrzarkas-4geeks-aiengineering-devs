# Revisión de observaciones durables — 2026-12-17

## 1. Task

Continuar la cobertura de caducidades e intentos rechazados tras la solicitud
«contninua». Alcance y aceptación previos en observations-plan.md. Captura de los
cinco tipos en outbox, autorización existente, ventana30d/primera bandera mensual,
escaneo acotado y checkpoint, fallos visibles/reintentos y recuperación real.
Skillvalidate-delivery leída explícitamente; informe guardado como entregable autorizado.

## 2. Change reference

fix/telemetry-reconciliation-and-remediation, base6328b4a. Sin staging/commit/push/PR.
La actualización de seguridad previamente aprobada se conserva; no nuevas dependencias.

## 3. Files inspected

CONTEXT/AGENTS/MemoryBank obligatorios e índices, Rules01/07/09/02/03/05/08 y alcance06,
convenciones/README pertinentes, diff de router/access_audit/outbox/source_coverage,
modelos y nueva0018, supply_observations/supply_producer, pruebas PostgreSQL y QA,
E2E/teardown, XML/JSON/logs y manifiesto completo incluidos archivos no rastreados.
No se infirió estado técnico del briefing ni se alteraron originales/Rules/MemoryBank.

## 4. Acceptance matrix

| ID | Estado | Método / evidencia |
|---|---|---|
| AC-01 | PASS | Contexto obligatorio en orden, índices/Rules/README/Git consultados |
| AC-02 | PASS | Suministros sintéticos y reglas30d/mensuales ya aprobadas; no PHI ni calendario/firma real inventados |
| AC-03 | PASS | API/lifecycle existentes, tablaauxiliar/checkpoint; sin endpoint/microservicio/ETL ni duplicación del frontend |
| AC-04 | PASS | Python/uv, sin dependencias nuevas, README bilingües y convenciones preservadas |
| AC-05 | PASS | Continuación explícita del almacenamiento de observaciones;0018nueva y hooks pertinentes; migraciones anteriores/protegidos ajenos intactos |
| AC-06 | PASS | Revisión de diff/artefactos/patrones sin secretos ni pacientes; payload sinstock/cuerpo/motivo/actor |
| AC-07 | PASS |898completas/139enfocadas0skips, reinicio real5tipos, Chrome/SQL y legacyupgrade pasan |
| AC-08 | PASS | Autorización/rechazo durable, captura de fechas/movimientos/lecturas/scan, primera bandera y checkpoint/reintentos verificados |
| AC-09 | PASS | Sólo componente/QA/docs del incremento; campos/contratos1.3 intactos y estado compartido no alterado |
| AC-10 | PASS | XML, observations-delivery-checks.json, outbox-live-restart.json, browser-results y legacyupgrade verifican conclusiones |

| Criterio del incremento | Estado | Evidencia |
|---|---|---|
| Intentos reconocidos y autorizados se guardan antes de422 | PASS | Cuatro clasesUS/UK,401anónimo/422sin scope sin evento; stock sigue10/unmovimiento |
| Fallo de captura es visible y atómico | PASS | Cinco escenarios503/rollback: intento, movimiento, lectura, scan y catálogo; checkpoint de la página no avanza si falla |
| Caducidad30d/stockpositivo/lote sobreartículo/primera bandera | PASS | Límites0/30/31/-1 y precedencia existentes; relecturas/races/no overwrite; legacyfirstflag adoptado con scopevalidado |
| Excluir históricos desconocidos/otro país y stockcero | PASS | Casos PostgreSQL dedicados y queryregional correlacionada |
| Escaneo acotado/progreso durable | PASS |105 productos, páginas100, cursor persistido/reanudado; flags y checkpoint en transacción |
| Riesgos tras cambio de fecha o por transcurso del tiempo | PASS | Catálogo transaccional y rollback; scanner periódico sinlectura, reloj sintético+1d sólo en pruebas |
| Reintento y reinicio de proceso | PASS |5pendientes/0capturas ->5entregados/5capturas, mismos2movimientos/saldo1; ledger sin duplicación |
| No reconstruir pasado ni declarar cierre global | PASS | Outbox/scan sinbackfill; UNPROVEN para periodos no observados/legados; calendario/gobernanza pendientes |

## 5. Validation commands

- `python3 docs/specs/telemetry-remediation/qa/run_validation.py <new-private-state>
  --full`: PASS salida0,898pruebas/0skips35.74s, freshhead0018/repeat y downgrade sólo
  sobre tablas vacías; business-final-tests.xml.
- Mismo runner `<prepared-private-state> --prepared`: PASS salida0,139pruebas/0skips16.52s;
  business-focused-tests.xml. La página del fallo se aísla al producto de esa prueba.
- `HC_VALIDATION_NODE_MODULES=<clean-locked-modules> python3
  docs/specs/telemetry-remediation/qa/live_validation.py <private-state>
  --outbox-restart --browser --coverage`: PASS salida0. Nuevo proceso5tipos y
  Chrome1test13.9s/SQL/20eventos; observations-live-tests.txt y browser-results.
- `python3 docs/specs/telemetry-remediation/qa/verify_legacy_upgrade.py <private-state>`:
  PASS salida0,0015->0018repetido; unmovimiento5, camposNULL, outbox/checkpointvacíos.
- `git diff --check`, AST/JSON/fences, hashesoriginales/definicioneslegacy/patrones:
  PASS; observations-delivery-checks.json. No pruebas contra datos o volúmenes reales.

No se repitió build/frontendunitario por cambios de backend/QA; E2E actual verifica
el códigoUI existente con Next16.4.5. El cierre de rutas ahora espera callbacks reales,
sin ignorar errores. Fallos intermedios de fixture/backlog/teardown quedan registrados.

## 6. Risks

Sólo development/test, telemetría habilitada y país configurado. Intentos no reconocidos
o no autorizados no crean una observación; no se guardan cuerpos. El catálogo confirma
fecha y flags juntos, pero no devuelve stock al administrador ni cambia su permiso.
SQL agrega movimientos por candidato; validar presupuestos de rendimiento antes deuso real.

Checkpoint no es snapshotglobal ni certificado de un mes. La simulación del scanner+1d
se aplica sólo al QA en ambos procesos, no a rutas normales ni a configuración productiva.
No se inventan flags de meses pasados, categorías/costes/países históricos ni calendarios.
Las métricas de durable_observations usan creación deoutbox, no un denominador de todos
los intentos anteriores. Retención real, acceso/regiones y revisión de Claire pendientes.
No se introdujo purga, procesamiento externo, PHI ni aprobación real de HIPAA/UKGDPR.

## 7. Corrective recommendations

Cerrar decisiones de calendario/reapertura y gobernanza antes deParte2; definir su
alcance propio. No migrar/activar el stack compartido sin autorización específica.
La captura técnica no implementa Prefect, ETL ni reporting de negocio.

## 8. Final status

**PASS** para el incremento sintético solicitado. No acredita completitud histórica,
operación clínica/producción ni entrega del pipeline.
