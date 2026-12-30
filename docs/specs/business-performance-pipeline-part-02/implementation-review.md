# Revisión de incremento — CLI y reintentos

# # Task y referencia

Comenzar la remediación incremental del SDD tras la indicación del usuario «comienza». Revisión read-only con [validate-delivery](../../../.agents/skills/validate-delivery/SKILL.md). Se distingue el incremento ordinario autorizado de los cambios protegidos todavía pendientes. Rama main, baseline6e84af8; sin staging/commit/push/PR. La revisión SDD anterior sigue siendo histórica y no certifica este runtime.

# # Archivos y evidencia inspeccionados

Contexto obligatorio/MemoryBank/Rules/README de la sesión; SPEC/PLAN/TASKS/RTM/reconciliación del expediente; diff completo tracked y contenidos de untracked. Runtime nuevo: pipeline.py, cli.py, errors.py; cambio pequeño en orchestration.retry_transient. Tests nuevos CLI/clasificación y dos ajustes tipados de fixtures transitorios existentes; README inglés/español del paquete. Artefactos XML/resultados y [estado actual](implementation-status.md), más la rueda normal verificada y la instalación existente refrescada offline/no-deps. No se incluyen archivos de secretos ni estado privado de PostgreSQL.

# # Matriz de aceptación

| Criterio | Estado | Método / evidencia |
|---|---|---|
| Incremento: clasificación selectiva | PASS | Unitarias permanentes/timeout/conexión/SQLSTATE/wrappers/cancelación/ciclo y callback; retries reales de Prefect en69PASS |
| Incremento: CLI reutilizable | PASS | Solicitud/claim/run concreto del dispatcher actual; ninguna copia de ETL; markers controlan0/1; parámetros2 |
| Incremento: CLI real desde raíz | PASS | exact-cli-tests.xml1PASS/11.28s; comando pythondata/pipelines/pipeline.py en venv con rueda normal; publicacionesSQL y fuente intacta |
| Incremento: compatibilidad Parte3/telemetría | PASS | Suite enfocada69PASS incluye subflows/boardpack/telemetryreport; sin cambio de contratos/handlers/KPI; comparador fuente antes/después |
| Incremento: packaging/entorno | PASS | Rueda incluyecli/errors/orchestration; instalaciónoffline sólo APIexistente0.1.0; pyproject/uvlock iguales; --help raíz y varianteuvfrozen/no-sync |
| Incremento: docs bilingües | PASS | README del paquete en inglés/español; estado/limitaciones y tareas actualizados de forma aditiva |
| Conformidad integral Parte2 | BLOCKED | D2-05 y autorizaciónG2sinrespuesta; cache/optional/meta/configregional y validación completa pendientes |
| AC-01 Contexto | PASS | READ en orden y Rules/README consultados antes de modificar |
| AC-02 Negocio | PASS | CuatroKPI originales,mesUTC yUSD/GBP separados; caducidad sin modificación; no PHI real/simulada |
| AC-03 Arquitectura | PASS | Entry point fino y código en paquete data existente, centralAPI reusada; subflows/pack intactos |
| AC-04 Rules | PASS | Nombres/uv/estructura/README bilingüe; no cambio Rules/MemoryBank |
| AC-05 Protegidos | PASS del incremento | Ningún.env/configarchivo/auth/auditoría/modelo/migración existente/CI/infra/source cambiado; nuevosstorage/cacheperfil retenidos hastaG2 |
| AC-06 Secretos/PHI | PASS | Diff/content scan sin privatekey/JWTliteral; fixtures sintéticas; passwords de QA sólo fuera del repo; XML sin fallos/dumps de DSN |
| AC-07 Tests | PASS del incremento |60unitarias,69suite enfocadaPG/Prefect,1CLIexacta; ninguna suma con suite histórica1028; AST/links/diff/hashes |
| AC-08 Criterios completos | BLOCKED | Incremento comprobado, pero el alcance total del SDD necesita decisiones/protegidos/pruebas restantes |
| AC-09 Scope | PASS | ListaexhaustivaGit: sólo paquete/entrada/tests/docsautorizados; briefingpreexistente conservado; stagingvacío |
| AC-10 Evidencia | PASS | XMLs y comandos/estado verificables; límites y NOT VERIFIED declarados |

# # Comandos y resultados

- `python3 /private/tmp/hc_bpp2_pg_validate.py`: PASS/exit0; PostgreSQL16.2nuevo, SHOWdata_directory verificado, cuatro bases QA con migraciones existentes/seeds; pytestseleccionado69PASS en79.09s. No usa.env ni datos compartidos.
- `python3 /private/tmp/hc_bpp2_exact_validate.py --prepared`: PASS/exit0;1casoCLIexacto. Última ejecución desde instalación normal de la venv, sinHC_BPP_INSTALLED_RUNTIME;11.28s. Reloj de fixtureQA2027 explícito en sitecustomize, sin parámetro de reloj en producto.
- Pytestunitario desde venvPython3.12.11, configuraciónsin.env/DB/bytecode/cache y HOMEprivado:60PASS,3deselected de integración; cli-retry-unit-tests.xml. Los casos de integración se ejecutan en la suite posterior, no se anuncian como skips.
- Hatch `build_wheel` con bibliotecas ya cacheadas: PASS/exit0; APIwheel normal incluye nuevos módulos. uvpipoffline/no-deps en target temporal y después venvexistente:PASS/exit0; sólo reinstalahealthcore-central-api0.1.0, sin dependencia nueva ni lock modificado.
- `services/central-api/.venv/bin/python data/pipelines/pipeline.py --help`:PASS/exit0 desde raíz, sinPYTHONPATHsrc. Contra rueda instalada, sinpaís/fecha inválida/configausente:exit2 esperado.
- Binario uvya disponible: `uv run --project services/central-api --frozen --no-sync python data/pipelines/pipeline.py --help`:PASS/exit0. Se evita sincronización automática de dependencias; varianteconfigurada, no prueba de instalación nueva de todo el monorepo.
- `git diff --check`, AST, enlaces, hashesdeprotegidos/briefing, XMLsinfallos/skips:PASS/exit0. Stagingvacío. ClusterQApropio detenido con exit0; archivos privados se conservan fuera del repositorio.

La primera prueba44PASS tuvo un warning de HOME noescribible; se corrigió el entorno de validación y las siguientes pasaron sinwarnings. El primer build no encontraba trove_classifiers; se añadió su copia cacheada al importpath de build, sin instalarla. uvno podía escribir en cacheexterna; se usó cachetemporal. No hubo rechazo del auto-review. Los resultados previos no se suman como nuevas pruebas de aceptación.

# # Riesgos y recomendaciones

Quedan pendientes las dos preguntas asíncronas: ratificación de caducidad (lotes distintos/equivalencia frente a countflags) y cambios protegidos específicos de cache persistente regional/auxiliar de diagnósticos mediante migración nueva sólo QA. AGENTS exige confirmación expresa de almacenamiento/auditoría/configuración; no se infiere de «comienza» ni de opciones preseleccionadas sin respuesta.

La CLI exige país explícito; defaultprevmonth válido sólo cuando el calendario/ventana lo permite, sin simular2027en uso normal2026. La espera30min es límite local de recuperación, no SLA. El dispatcher tiene su presupuesto durable separado de los retries de task. Una ejecuciónInterrupted delega en recovery actual. No se declara conformidad completa, piloto/producción ni suite completa nueva.

Continuar cache/optional/metadata trasG2, y KPItrasD2-05; completar T04–T16 según evidencia y mantener fuente/Parte3. No commit/push/PR/deploy sin autorización separada.

# # Final status

**BLOCKED** para entrega integral de la remediación Parte2 por decisiones/autorizaciones pendientes. El incremento autorizado de CLI y clasificación de reintentos pasó sus verificaciones; BLOCKED no equivale a PASSdelproyecto completo.


## Revisión posterior vigente —2026-12-30

Este contenido conserva el baseline/historia. La ratificación y autorización posterior cierran G1/G2; ver [conformidad vigente](current-compliance.md), [autorización](authorization-2026-12-30.md) y [revisión del incremento autorizado](resilience-delivery-review.md). Los estados anteriores no describen el runtime actual. Se mantiene la limitación de calendario2027 y el alcance exclusivamente sintético.
