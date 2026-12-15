# Revalidación de Telemetry Event Storage — 2026-12-15

Rama: `feature/telemetry-event-storage`. HEAD/baseline: `3208eaaaad5c9708436ba554fe6f1502b9f2992d`. Alcance: almacenamiento existente, desarrollo sintético aislado; ningún cambio de producto. Autorización: el desarrollador respondió **«adelante»** a la solicitud concreta de ejecutar el [plan](revalidation-plan-2026-12-15.md), incluyendo recursos temporales, migraciones/tests y su limpieza.

## Resultado ejecutado

| Verificación | Resultado de esta ejecución | Evidencia |
| --- | --- | --- |
| Migraciones PostgreSQL16 | PASS: fresh0001→0014,0013→0014,repeatedhead,roundtrip0014→0013→0014 vacío | Adapter run_backend, tres DB nuevas en tmpfs |
| Suite backend completa | **849 passed,0failed/errors/skipped,21.85s,exit0** | [JUnit nuevo](revalidation-backend-tests-2026-12-15.xml) |
| Almacenamiento dentro de full | 90 casos incluidos en849 | JUnit por classname storage; no sumar como suite distinta |
| Next QA | **73 passed en9 archivos,3.13s,exit0** | Imagen QA existente,Node24.21.0,fuentes ro,network=none |
| Tipos/contrato Next | types:check y typecheck PASS,exit0 | Misma ejecución QA; sin regenerar fuentes/snapshots |
| Chrome E2E | Entrada y salida desde Next HTTP201/201; técnico legacy HTTP200 ACK2 | Harness existente con Node22.23.4 y Chrome headless |
| Assets telemetría | 6 archivos servidos idénticos SHA256 al checkout | runtime/service/context/transport/validation/contract |
| Observación SQL independiente | 2 movimientos,saldo4,inbound/outbound y session/navigation confirmados | observe_database,conexión diferente al request |
| Minimización | Sin userId/sessionId en eventos persistidos; tags allowlisted | Tests reales y observador SQL |
| Preservación | 0archivos rastreados cambiados por runtime; refs previas intactas | Snapshot733 y manifiesto fase0; JUnit/log históricos conservados |
| Limpieza de servicios QA | Cuatro containers y su red retirados; container QA auto-retirado | IDs/labels/inventario comprobados; containers previos conservados |
| Limpieza privada | Directorio temporal propio eliminado tras exportar evidencia saneada | Sin estado de conexión ni logs privados retenidos en el expediente |

Resumen estructurado e identidades de imágenes/recursos: [revalidation-results-2026-12-15.json](revalidation-results-2026-12-15.json). JUnit exportado conserva testcases/outcomes y elimina sólo stdout/stderr/properties; no se publican estado de conexión, claves, JWT ni logs privados. Los resultados anteriores del2026-12-09 y la auditoría del2026-12-14 permanecen como historia.

## Aislamiento y comandos realmente ejecutados

Se creó `/private/tmp/hc-telemetry-review-20261215-d3lm7ydw` privado para wrappers,estado y outputs. El PostgreSQL `hc-telemetry-storage-8490d10910` usó image postgres:16-alpine existente, memoria384MiB,tmpfs256MiB y puerto127.0.0.1:43985, sin montajes persistentes. Sus DB telemetry_validation,inventory_validation_storage y telemetry_storage_upgrade estaban vacías antes del setup. Todos los datos,seeds,keys y actors fueron sintéticos.

El driver temporal ejecutó secuencialmente stages `start`, `backend`, `next`, `e2e-start`, `browser` y `observe`,todos exit0. La implementación fuente de cada adapter fue la de `qa/` con su `__file__` original. El wrapper sólo redirigió la línea `xml=str(root/'docs/specs/telemetry-event-storage/backend-tests.xml')` a `xml=str(Path(tempfile.gettempdir())/'backend-tests.xml')` y registró nombres de recursos creados. No cambió guards,fixtures,SQL,tests,skip handling ni código de producto.

El entorno hijo conservó PATH/HOME necesarios para tooling local, con TMPDIR propio y PYTHONDONTWRITEBYTECODE=1. Los adapters deshabilitaron dotenv y generaron sus credenciales efímeras. No se leyó .env ni se ejecutó Compose,install,pull,build o despliegue. Podman necesitó escalación para el socket local; las operaciones correspondían al plan autorizado y no hubo rechazo del revisor automático.

Comandos internos ejecutados:

- Python3.12.11 existente → `qa/start_database.py`,sin reutilizar un recurso previo.
- Python → `qa/run_backend.py STATE --full`,mediante wrapper temporal: migraciones,seeds y pytest con JUnit nuevo,0skips exigidos. NullPool sólo adaptó el proceso legacy; storage_integration comprobó el pool compatible con la aplicación.
- `podman run --rm --network=none --pull=never --entrypoint sh` sobre `localhost/healthcore-rag-backoffice-test:local`,con src/tests/contracts/scripts/config ro → `node --version && pnpm test && pnpm types:check && pnpm typecheck`.
- Python → `qa/start_e2e_stack.py STATE`,sin segundo argumento: DB telemetry_storage_e2e fresca,red propia y API/Next/proxy nuevos; checks de IDs/labels,mounts ro y readinessHTTP200.
- `/opt/homebrew/opt/node@22/bin/node qa/browser_e2e.mjs STATE` → Chrome headless,Next in5/out1 y técnico legacy.
- Python → `qa/observe_database.py STATE`,mismo TMPDIR → SQL independiente de movimientos,eventos y tags.
- Limpieza por IDs guardados → stop de cuatro containers propios y remove de su red; verificar ausencia del QA auto-retirado y conservación de todos los IDs/nombres de containers que estaban corriendo antes.

La API E2E montó el app actual ro; Next usó la imagen preexistente del2026-11-29. Sus seis assets JS fueron comparados con el checkout. Esa comparación no certifica todos los bundles React/Next; las pruebas Next QA sí usaron las fuentes actuales ro. No se construyó otra imagen para alterar esta limitación de procedencia.

## Aceptación y trazabilidad actuales

| Criterio | Estado dentro del alcance aprobado | Evidencia actual |
| --- | --- | --- |
| AC-STO-01 | PASS | Rama/HEAD/ref/snapshot/diff preservados |
| AC-STO-02 | PASS | test_real_schema_types_indexes_defaults_constraints_and_pool y migraciones PostgreSQL16 |
| AC-STO-03 | PASS | HTTP real casos5/0,3/2,0/4; ACK5/5/4,filas5/3/0 y resultados internos |
| AC-STO-04 | PASS | Envelope/auth/contexto/unknowns sin inserts,ASGI y PostgreSQL |
| AC-STO-05 | PASS | Multirow único,error PostgreSQL rollback,batch commit y pool devuelto |
| AC-STO-06 | PASS | Mapping39tipos,UTC/Decimal/JSONB y minimización |
| AC-STO-07 | PASS_FOR_LOCAL_QA | Sin rutas mutables; rol QA INSERT-only probado; runtime compartido no promovido como INSERT-only |
| AC-STO-08 | PASS_FOR_EXISTING_SURFACES | Frontend/modelos/JSON intactos,tipos QA y ACK/assets/E2E; límite de bundles declarado |
| AC-STO-09 | PASS_FOR_EXISTING_SURFACES | In/out Next y técnico legacy persistidos,SQL independiente; no captura general Next |
| AC-STO-10 | PASS | Full849 sin skips,Next73 ytypes checks; Node75previo conservado,no vuelto a sumar |
| AC-STO-11 | PASS_FOR_LOCAL_SYNTHETIC_SCOPE | Report/JSON/JUnit,saneado,preservación y cleanup; revisión final del alcance local PASS |

TEL-R02–05 tienen ejecución y evidencia actuales; TEL-R06 confirma recursos retirados y preservación; TEL-R07 requiere revisión final documental/seguridad/diff. TEL-RV-001 se satisface por aprobación previa; RV-002 por guards/tmpfs; RV-003 por hashes y separación de outputs; RV-004 por resultados y0skips; RV-005 no requirió reparar producto porque no hubo pruebas fallidas.

## Límites conservados

AUD-01 sigue pendiente y fuera de alcance: la configuración general Next puede anunciar un origen interno que el módulo rechaza. La captura técnica probada usa legacy; no se anuncia esa limitación como resuelta.

No hay deduplicación/outbox ni garantía de entrega completa; respuestas perdidas pueden duplicar filas y colas efímeras pueden perder eventos. Ocho tipos siguen sin canales/productores completos. No se introduce retención,purga,datos reales,transferencia sanitaria US/UK,aprobación de Claire ni certificación HIPAA/UK GDPR. El rol QA no cambia permisos de la instalación habitual. Este resultado sólo acredita el almacenamiento y superficies aprobadas en entorno sintético local.

No se realizaron commits,push ni PR. El diff de entrega contiene documentación y evidencia nuevas del expediente, con las aplicaciones y las fuentes protegidas intactas.

## Revisión final de entrega

**PASS para el alcance local sintético aprobado.** Contexto/Rules,autorización,criterios,evidencia,seguridad,diff ypreservación revisados conforme a validate-delivery. Todas las validaciones obligatorias del plan pasaron,sin skips de integración;cleanup completo. Los gates reales yAUD-01 permanecen fuera del alcance,yla evidencia no certifica producción. Enlaces/JSON/JUnit/hash/refs/staging ydiff whitespace PASS.
