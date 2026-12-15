# Plan de revalidación aislada — Telemetry Event Storage

Revisión iniciada el2026-12-14 y ejecutada el2026-12-15, Europe/Madrid. Rama `feature/telemetry-event-storage`; baseline `3208eaaaad5c9708436ba554fe6f1502b9f2992d`. Estado: **AUTHORIZED / PASS_FOR_LOCAL_SYNTHETIC_SCOPE**. El desarrollador aprobó el plan completo con «adelante»; [informe de ejecución](revalidation-report-2026-12-15.md),[resultados](revalidation-results-2026-12-15.json). [SDD](spec.md), [tareas](tasks.md), [matriz](traceability-matrix.md), [auditoría](functional-audit-2026-12-14.md).

Las secciones «propuesto/antes de autorización» conservan el plan revisado que recibió aprobación. No indican tareas todavía pendientes: la ejecución completó full849sin skips,Next73/tipos,Chrome/SQLindependiente y limpieza de recursos/estado privado. AUD-01 permanece fuera de alcance y no se modificó producto.

## Decisión de alcance

Revalidar el módulo existente mediante fuentes y pruebas existentes. No hay nueva implementación de producto propuesta. Se conservan TEL-STO-001–010, ACK recibido, contrato1.3.0, modelos, frontend y decisiones ADR-001–005. La rama vigente reemplaza sólo la referencia de trabajo TEL-GIT-001 por instrucción explícita de la nueva solicitud; la rama histórica permanece intacta.

Incluye, tras autorización concreta: preparación QA temporal; migraciones existentes y seeds sintéticos en DB nuevas; pruebas SQL y regresión backend; pruebas Next y tipos en contenedor QA sin red; E2E de inventario Next y captura técnica legacy; observación PostgreSQL independiente; limpieza de recursos creados en esta ejecución; resultados separados de los históricos.

AUD-01, la captura general Next con origen interno, queda como limitación fuera de alcance. No se modifica frontend/config/proxy para resolverla. El E2E no debe declarar esa captura operativa. Idempotencia/outbox, nuevos productores, retención, permisos del stack compartido, datos reales, despliegue, commits/push/PR permanecen fuera de alcance.

## Preflight ya realizado — sólo lectura

| Elemento | Evidencia observada | Qué no demuestra |
| --- | --- | --- |
| API Python | Virtualenv existente Python3.12.11 y dependencias; audit207+2skip | No resultado SQL nuevo |
| Podman | CLI y socket accesibles tras escalación de lectura | No creación/arranque autorizado |
| PostgreSQL | `podman image exists docker.io/library/postgres:16-alpine`, exit0 | No DB disponible ni migrada |
| API E2E | `docker.io/library/healthcore-inventory-validation-backend:latest`, exists exit0 | No procedencia del build actual probada |
| Next E2E | `docker.io/library/healthcore-inventory-validation-backoffice-next:latest`, exists exit0 | No paridad de todos los bundles con checkout |
| Proxy | `docker.io/library/nginx:1.27-alpine`, exists exit0 | No arranque ni conexión de red |
| Next QA | `localhost/healthcore-rag-backoffice-test:local`, exists exit0 | Node/deps dentro de imagen por comprobar al ejecutar |
| Harness browser | `/opt/homebrew/opt/node@22/bin/node --version`: v22.23.4; Playwright1.63.0 ya instalado, engine>=20 | No ejecución de Chrome |
| Chrome | Ejecutable instalado en Applications | No E2E ni perfil creado |

Las primeras cuatro consultas Podman fueron impedidas por el sandbox del socket; las consultas de lectura escaladas pasaron. No hubo rechazo del revisor automático ni cambios de estado. No se instalarán dependencias ni se harán pulls. Si una imagen/dependencia desaparece o resulta incompatible, se registra el bloqueo; no se sustituye por una descarga automática.

## Recursos y operaciones que requieren aprobación

Se pide autorización para la secuencia completa siguiente, incluyendo limpieza de sus propios recursos. Esta aprobación no autoriza escribir producto ni intervenir en la instalación habitual.

| Recurso | Creación/uso propuesto | Límite comprobable |
| --- | --- | --- |
| Directorio de ejecución | Nuevo directorio aleatorio bajo `/private/tmp/hc-telemetry-review-20261215-*`; logs/estado/wrapper/outputs | Directorio0700, estado/secrets0600, sin .env ni output de secretos |
| PostgreSQL QA | Un container nuevo `hc-telemetry-storage-*`, label `io.healthcore.telemetry-validation=true`; image existente; tmpfs256MiB, memoria384MiB | Puerto asignado sólo127.0.0.1; sin volúmenes existentes; IDs/montajes registrados |
| DB de regresión | telemetry_validation, inventory_validation_storage, telemetry_storage_upgrade dentro de ese container | Vacías antes de setup; ninguna conexión a la DB habitual |
| DDL/seeds/tests | Migrar0001→0014; upgrade0013→0014/repeat/roundtrip vacío; seeds y pruebas sintéticas | El downgrade y tests que alteran datos sólo en estas DB desechables nuevas |
| Rol QA | Roles temporales de tests dentro del PostgreSQL nuevo; INSERT y comprobaciones de denegación | No tocar roles/runtime/migrator del stack compartido |
| Contenedor Next QA | Nuevo container etiquetado/prefijado, image test existente, `--network=none`, montajes de fuentes ro | Sólo tests/tipos; scratch dentro de container; `--rm` tras terminar |
| DB E2E | telemetry_storage_e2e nueva dentro del mismo PostgreSQL, después de regresión | Nunca reutilizar tablas ya pobladas por tests full |
| Red E2E | Nueva `hc-tel-storage-net-*`, etiqueta de QA; conectar sólo container PostgreSQL de esta ejecución | Independiente de redes compartidas; no implica garantía de ausencia de egress |
| Servicios E2E | Tres containers nuevos hc-tel-storage-api/ui/proxy-* con imágenes existentes | API fuentes ro; legacy/proxy ro; puertos loopback; no reemplazar containers habituales |
| Browser | Chrome headless con perfil temporal, JWT/keys sintéticos y endpoints de QA | Sin trazas/HAR/video/capturas con secretos; cerrar al terminar |
| Limpieza | Stop/remove sólo IDs/prefijos/labels propios y red nueva; eliminar directorio temporal propio tras exportar evidencia saneada | No borrar archivos previos, volúmenes o recursos compartidos; autorización incluye estas eliminaciones propias |

El número esperado es un container DB, un container QA breve y tres E2E; el QA termina antes del E2E. Si hay que crear un recurso adicional, descargar imágenes, instalar tooling o reparar producto/configuración, se detiene el alcance afectado y se solicita aprobación concreta.

## Secuencia ejecutable y guards

### TEL-R02 — Autorización y preparación

Registrar la aprobación de estas operaciones. Revalidar branch/HEAD/status y hashes; registrar los IDs de imágenes, versión Node24 del QA y provenance disponible. Volver a comprobar images con `--pull=never` y tooling; no iniciar ni modificar Podman machine si deja de estar disponible.

Crear directorio temporal privado y un entorno de proceso controlado: conservar sólo PATH/HOME/TMPDIR necesarios para tooling local, sin leer .env ni trasladar credenciales de aplicaciones; generar claves/JWT/DB efímeros en los adapters. Configurar TMPDIR al directorio de esta ejecución y PYTHONDONTWRITEBYTECODE=1. Los adapters ya deshabilitan dotenv mediante Settings.model_config; comprobarlo antes de usarlos.

Revisar `qa/start_database.py`, `qa/run_backend.py`, `qa/start_e2e_stack.py`, `qa/browser_e2e.mjs`, `qa/observe_database.py` y `qa/cleanup.py` antes de cada etapa. No usar modo de reutilización de container/red ni `--prepared` en la primera ejecución.

### TEL-R03 — PostgreSQL y backend full

Usar el virtualenv existente para `qa/start_database.py` sin argumento de recurso previo. Este adapter crea un PostgreSQL nuevo y estado temporal; capturar el state_file sin imprimir su contenido. Validar ID, label, tmpfs, ausencia de volúmenes/montajes persistentes y puerto127.0.0.1. Guardar los IDs inmediatamente para cleanup incluso si una etapa posterior falla.

Ejecutar la lógica de `qa/run_backend.py <state_file> --full`. Antes, usar un wrapper sólo temporal que lea el script original, conserve su `__file__` para resolver el checkout y cambie exclusivamente el destino de JUnit a `<run_dir>/backend-tests.xml`; no escribir el script del repositorio. TMPDIR separa su log final. El wrapper no cambia fixtures, tests, guards, skips, SQL ni resultados. Capturar stdout/stderr en log privado y exportar únicamente evidencia revisada/saneada.

Esta redirección es necesaria: el runner original escribe `docs/specs/telemetry-event-storage/backend-tests.xml`, que contiene resultados históricos. No sobrescribir ese archivo ni su log. Si la expresión del destino no coincide exactamente con la versión revisada, abortar el wrapper antes de ejecutar.

El runner exige DB vacías, prepara las tres, prueba downgrade0014→0013 únicamente antes de seeds/test en telemetry_storage_upgrade, y luego ejecuta suite completa con cero skips. NullPool sólo adapta el legacy full; storage_integration impone el pool compatible con aplicación. No quitar estos guards ni modificar pruebas para pasar.

Aceptación: comando exit0, JUnit sin fallos/errores/skips obligatorios; casos de esquema/índices/defaults, 5válidos/3+2/4inválidos, bulk único, rollback real, pool devuelto, mapping UTC/Decimal/JSONB, auth/contexto y QA INSERT-only. No exigir exactamente849 casos: esa cifra es histórica, el conteo debe provenir de la nueva suite.

Si falla un test, conservar resultado y diagnóstico; no repetir una full sobre DB poblada ni ejecutar reparación de producto. Una repetición justificada requiere container nuevo del mismo alcance autorizado y limpieza del anterior, nunca el volumen habitual.

### TEL-R04 — Next y tipos en QA sin red

Usar el image test existente con nombre/prefijo/label de esta ejecución, `--network=none --pull=never`, y mounts read-only de `uis/backoffice/{src,tests,contracts}`; incluir configuración/scripts actuales ro cuando se comparen contra checkout. Scratch/caches sólo dentro del container. No ejecutar pnpm install, build/prebuild, assets:sync o types:generate.

Ejecutar los scripts existentes `pnpm test`, `pnpm types:check` y `pnpm typecheck`, verificando antes Node>=24<25. types:check genera su comparación en tmp, no en src; tsc incremental sólo puede escribir en scratch. Registrar commands/exit/counts y comprobar hashes del frontend después. Reejecutar el módulo Node75 sólo si hay un cambio/fallo que justifique repetirlo; su resultado actual ya está en la auditoría.

Aceptación: Vitest sin fallos/skips obligatorios, tipos/contrato exit0, sin regeneración de snapshots/fuentes. Si imagen/deps/config no representan el checkout, registrar el límite y no atribuir PASS global; no reconstruir ni instalar por inferencia.

### TEL-R05 — E2E y SQL independiente

Después de las etapas intensivas DB, ejecutar `qa/start_e2e_stack.py <state_file>` sin segundo argumento. Verificar labels y sólo recursos nuevos; el adapter crea DB fresca/network/API/UI/proxy. Persistir IDs conforme se creen para que un fallo parcial no deje recursos sin inventario: si es necesario, el wrapper temporal sólo añade registro de IDs al orchestrator, sin cambiar comportamiento del producto.

Usar `/opt/homebrew/opt/node@22/bin/node qa/browser_e2e.mjs <state_file>`. TMPDIR dirige el resultado JSON al run_dir. Seguir con el virtualenv y `qa/observe_database.py <state_file>` utilizando el mismo TMPDIR. No apuntar estos adapters a localhost3000/3001/8080 ni a conexiones de la instalación habitual.

Aceptación: API/UI saludables; seis assets de telemetría servidos idénticos por SHA; entrada5/salida1 HTTP201 desde Next; técnico session_started/navigation_viewed desde legacy con HTTP200/ACK y headers; SQL independiente confirma dos movimientos, saldo4, eventos exactos y tags permitidos. Registrar imageIDs de UI y qué procedencia se pudo verificar: los seis hashes JS no certifican todos los bundles React/Next.

Este E2E mantiene la limitación AUD-01. No afirmar corrección de navegación general Next ni completitud de39 productores. No aumentar deadlines o modificar colas para ocultar pérdida; conservar diagnóstico si un evento no se confirma.

### TEL-R06/07 — Limpieza y entrega

En success/failure, cerrar Chrome/clients y usar cleanup sólo para nombres/IDs/labels creados aquí. La etiqueta por sí sola no basta: comprobar inventario de esta ejecución, prefijo y ausencia de recursos compartidos. Si start_e2e falló antes de escribir state, usar el inventario parcial de IDs, no un barrido genérico por label.

Exportar evidencia saneada con nombres nuevos al expediente: resumen de backend/JUnit, resumen Next, resultado E2E/SQL, inventario de recursos y revisión de preservación. Revisar logs/JUnit antes de incorporarlos; no publicar estado de conexión/tokens ni valores de parámetros SQL. Eliminar sólo el directorio privado creado aquí tras exportación y detener/eliminar recursos propios autorizados.

Comparar ramas previas y hashes del manifiesto inicial. Lista final esperada: sólo documentación/evidencia en docs/specs/telemetry-event-storage; ninguna aplicación/protegido modificado. Evaluar AC-STO-01–11 por evidencia de esta ejecución y aplicar validate-delivery. Si falta una prueba obligatoria, marcar el criterio NOT_RUN/BLOCKED y no declarar revalidación integral PASS.

## Matriz de aceptación de ejecución

| Criterio | Etapa / evidencia mínima | Estado antes de autorización |
| --- | --- | --- |
| AC-STO-01 | R02/06/07, rama/refs/hash/alcance | Documental verificado; comparación final pendiente |
| AC-STO-02 | R03, PostgreSQL16 schema/defaults/CHECK/4índices con PK | NOT_RUN actual |
| AC-STO-03 | R03, ACK/contadores y filas reales5/3/0 | Sólo dobles revalidados |
| AC-STO-04 | R03, envelope/security/clinical scope cero inserts | ASGI actual; DB pendiente |
| AC-STO-05 | R03, un bulk/rollback/commit/pool reales | Compilación/lifecycle actual; DB pendiente |
| AC-STO-06 | R03,39mapping, UTC/Decimal/JSONB/minimización | Mapping actual; DB pendiente |
| AC-STO-07 | R03, no mutable routes y rol QA INSERT-only real | Sin ruta mutable actual; rol compartido no certificado |
| AC-STO-08 | R04/05/06, hash/model/JSON/ACK/assets/tipos | Node/parity actual; integrado pendiente |
| AC-STO-09 | R05, Next in/out+legacy técnico+SQL observado | NOT_RUN actual; AUD-01 expresamente fuera |
| AC-STO-10 | R03/04, suite full/Next/tipos sin fallos/skips obligatorios | NOT_RUN actual |
| AC-STO-11 | R07, evidencia honesta/diff/revisión de entrega | Revisión documental previa, ejecución pendiente |

## Registro de la aprobación solicitada inicialmente

Antes de ejecutar se solicitó crear/usar/eliminar únicamente estos recursos temporales, aplicar migraciones y pruebas sintéticas dentro de ellos y guardar evidencia saneada. El desarrollador respondió «adelante»; esa aprobación se aplicó a R02–06. No autorizó implementar o corregir producto. Los resultados nuevos y la limpieza completada están en el informe de ejecución.

AGENTS exige confirmación expresa para infraestructura/entornos y «ejecutar operaciones destructivas o que alteren datos», además de eliminar archivos/directorios; la aprobación de revisar el SDD no cubre por inferencia el roundtrip/DDL/tests/cleanup. Los scopes de persistencia y datos reales mantienen sus gates propios. La skill de revisión no concede permiso de ejecución ni requiere una aprobación adicional para la revisión documental ya autorizada.

## Cierre de la revisión documental

| Criterio | Estado / evidencia verificable |
| --- | --- |
| RV-AC-01 | PASS, spec/plan distinguen rama y baseline vigentes de historia; refs comprobadas |
| RV-AC-02 | PASS, sólo revalidación propuesta; AUD-01 fuera de alcance, ningún contrato funcional cambiado |
| RV-AC-03 | PASS, inventario/operaciones/guards/limpieza descritos antes de solicitar autorización |
| RV-AC-04 | PASS, cinco requisitos TEL-RV, tareas TEL-R00–07 y criterios AC-STO-01–11 trazados; enlaces locales comprobados |
| RV-AC-05 | PASS,728 archivos originales intactos; sólo cinco documentos autorizados modificados; staging vacío |
| RV-AC-06 | PASS para documentación, diff/checks/contexto/alcance revisados; ejecución sigue pendiente |

En la revisión documental no se repitieron pruebas por cambios de documentos; la aprobación posterior permitió la ejecución aislada del2026-12-15. La evidencia enfocada previa se conserva como auditoría del2026-12-14, sin convertir sus dos skips en PASS; la suite completa nueva849/0skip sí acredita integración del alcance aprobado. La autorización procede del desarrollador, no de existir este documento.
