# Revisión de entrega — renovación y cancelación T14

## 1. Task

Continuación autorizada mediante «continua» después de explicar T14. Alcance:
renovación del worker sintético, cancelación y recuperación de checkpoints,
pruebas aisladas y documentación. Criterios en [liveness-plan.md](liveness-plan.md).
No equivale al cierre de todo T14 ni de la Parte 2.

## 2. Change reference

Rama `feature/business-performance-pipeline-design`, HEAD `b5d0fd3`. Cambios
locales sin commit/push; staging vacío. No se migró ninguna base compartida.

## 3. Files inspected

Contexto obligatorio en orden, Memory Bank/convenciones, Rules 01–05/07–09,
README raíz/services/API/reporting y skill validate-delivery. Implementación
jobs/liveness, modelos y migración 0023 intactos, orchestration/calendar/scheduler,
tests de Prefect/publicación y nueve casos nuevos. Git, snapshot de 122 archivos
preexistentes, XML finales e históricos y hashes del código probado.

Siete archivos preexistentes cambiados: jobs.py, README bilingües de reporting,
PIPELINE_DESIGN.md y tasks/plan/implementation-readiness. Nuevos: liveness.py,
test_business_liveness.py, plan/revisión/checks y cuatro XML de evidencia.
Los otros 115 archivos preexistentes permanecen iguales al inicio del incremento.

## 4. Acceptance matrix

| Criterio | Estado | Método y evidencia |
|---|---|---|
| L01 renovación CAS vigente | PASS | Test PostgreSQL de token/entorno/expiración/estado; renovación real con reloj DB |
| L02 exclusión después del plazo original | PASS | Trabajo continúa tras plazo de un segundo y otro dispatcher no puede reclamar |
| L03 pérdida/fallo/timeout | PASS | Tres inyecciones después del arranque; trabajo cancelado, cero publicación y nuevo token intacto |
| L04 cancelación y recuperación | PASS | Cancelar tras Extracted/Transformed/Completed; mismo snapshot/output y marker; tercer intento terminal libera ventana |
| L05 errores seguros | PASS | WorkerLeaseLost usa código fijo; excepciones DB no se registran ni se exponen; fixtures sintéticas sin PHI |
| L06 compatibilidad/calendario | PASS | Suite completa y tests Prefect; calendario 2027 sin fallback conservado |
| AC-01 contexto | PASS | Lecturas de sesión y fuentes enumeradas arriba |
| AC-02 negocio | PASS | Cuatro KPI/monedas/origen sin cambios; límites sintéticos explícitos |
| AC-03 arquitectura | PASS | Módulo interno en API central, sin otro servicio |
| AC-04 Rules | PASS | Rules intactas, README bilingües, sin dependencias nuevas |
| AC-05 protección | PASS | Hashes de 115 archivos preservados; no auth/env/infra/CI/Memory Bank/Rules ni migraciones cambiadas |
| AC-06 secretos/PHI | PASS | Revisión de contenido y scan acotado de claves privadas/JWT sin hallazgos; UUID/fixtures sintéticos |
| AC-07 validación | PASS | Suite final 1.009/0 fallos/0 errores/0 skips; AST y diff --check |
| AC-08 aceptación | PASS | L01–L06 verificados para este incremento, no para todo T14 |
| AC-09 diff | PASS | Siete cambios preexistentes permitidos; nuevos módulos/tests/evidencia en alcance; staging vacío |
| AC-10 evidencia | PASS | XML, checks/hashes, código idéntico al checkout aislado y guard de alcance |

## 5. Validation commands

Comandos reales sobre checkout desechable y contenedor tmpfs nuevo, sin .env
ni volúmenes existentes:

```sh
python3 /var/folders/gk/8kswhhq94555gy57xn_y2z680000gp/T/hc-bpp-liveness-by4ti003/validate.py liveness
python3 /var/folders/gk/8kswhhq94555gy57xn_y2z680000gp/T/hc-bpp-liveness-by4ti003/validate.py full
git diff --check
```

- Enfocada inicial: PASS/exit 0, 14 pruebas antes de añadir timeout y límite de
  intentos; no se presenta como ejecución del código final.
- Completa inicial: FAIL/exit 1, 1.008 PASS y una prueba nueva fallida. La
  renovación podía fallar antes del arranque del executor, invalidando la
  expectativa de esa prueba. Se corrigió la sincronización con un evento explícito;
  se conservan assertions de cancelación/estado/publicación y el XML histórico.
- Repetición completa con código final: PASS/exit 0, 1.009 pruebas en 105,89 s,
  sin fallos/errores/skips. Incluye nueve casos nuevos y Prefect real.
- Los nueve casos en [liveness-tests.xml](liveness-tests.xml) son un subconjunto
  de [liveness-full-tests.xml](liveness-full-tests.xml), no otra ejecución.
- Migraciones fresh/repeated/empty downgrade-upgrade y seeds sintéticos: PASS
  en las instancias propias; ambos contenedores de suites completas se detuvieron.
- AST, identidad código probado, scan acotado, 18 descripciones/dependencias/
  criterios originales conservados y diff --check: PASS.

El helper temporal sólo adapta selección/evidencia de QA; no cambia los scripts
del repositorio ni configura un deployment. Ver [liveness-checks.json](liveness-checks.json).

## 6. Risks

Cancelación cooperativa: no garantiza detener llamadas bloqueantes ni procesos
remotos que ignoren cancelación. Ante pérdida de token se cancela el trabajo local;
el fencing/transacción del publisher siguen siendo controles independientes.
La recuperación no sobrescribe otro token ni renueva reservas vencidas; con DB
indisponible deja caducar la reserva. Los intentos siguen limitados a tres.

El lease renovado es liveness interno, sin nuevo campo público ni auditoría.
Correlación Prefect y observabilidad completa/aceptación de operación quedan
pendientes en T14. Calendario sólo 2027; no se inventan festivos de otros años.
T16/T17/Parte 3 pendientes. Sin aprobación clínica, Cloud, datos reales o producción.

## 7. Corrective recommendations

Completar correlación/observabilidad T14; después mapear AC01–12 y escenarios
en T16, revisar candidato/Git en T17. Mantener los XML fallidos como historia.
No rehacer telemetría ni ampliar calendario/infraestructura por inferencia.

## 8. Final status

**PASS** para el incremento sintético de renovación, cancelación y recuperación.
No declara T14 completo, aceptación académica global ni autorización de producción.
