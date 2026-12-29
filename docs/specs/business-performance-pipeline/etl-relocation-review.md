# Revisión de entrega — ubicación del ETL

## 1. Task

«Ejecuta el cambio»: trasladar el ETL a data/pipelines según el enunciado de
Parte1, manteniendo una API central y el comportamiento validado dePartes2/3.
Alcance y aceptación en [plan](etl-relocation-plan.md). validate-delivery aplicado
como revisión; no concede permisos para operaciones Git o despliegue.

## 2. Change reference

Baseline main ebcd8b8, posterior a PR9. Cambios actuales sin commit/push.
El briefing original preexistente sigue sin seguimiento y permanece intacto.

## 3. Files inspected

Contexto obligatorio, índices/Rules/convenciones y README relevantes consultados
en esta sesión. Enunciado exacto y briefing; diseño/SDD/revisiones previas;
14módulos ETL antes/después, requests y adaptador HTTP, fuente closure, wiring,
DTO/models/router, tests, Hatch/Docker/ignore, ruedas normal/editable y XML nuevo.
El cambio de source_closure es únicamente el import interno de revisiones.
Migraciones, auth, report/analysis y contratos públicos permanecen intactos.

## 4. Acceptance matrix

| Criterio | Resultado | Método/evidencia |
|---|---|---|
| R01 ubicación única | PASS |14módulos trasladados a src/healthcore_business_performance; sin módulos ETL legacy ni wrappers duplicados |
| R02 delegación HTTP | PASS | requests.monthly_pack/run_status/submit; adaptador traduce PipelineRequestError; pruebas HTTP202/replay/roles y polling pasan |
| R03 equivalencia | PASS | AST de14módulos idéntico salvo imports; lógica de tests conservada;1028PASS con cálculo/marker/recovery/cancelación y subflows reales |
| R04 packaging | PASS | Ruedas normal/editable contienen16módulos; CLI instalado sin PYTHONPATH fuente, plan2ventanas; OpenAPI idéntico; Docker base construida y export de dependencias equivalente |
| R05 preservación | PASS | Router/DTO/modelos/telemetría report/analysis y migraciones/auth protegidos conservados; fuente sólo import de revisiones; briefing hash intacto |
| R06 documentación | PASS | Diseño/mapeo, spec/tasks y README bilingües actualizados con ubicación y límites |
| AC-01 contexto | PASS | Fuentes obligatorias y Rules leídas durante la sesión |
| AC-02 negocio | PASS | Cuatro KPI, clínica-mes UTC y USD/GBP sin FX ni PHI |
| AC-03 arquitectura | PASS | ETL en data; HTTP/modelos compartidos en API central; sin segundo servidor |
| AC-04 Rules | PASS | Convenciones y README bilingües; Rules/Memory Bank intactos |
| AC-05 autorización | PASS | Encargo explícito del traslado/imports/CLI/empaquetado; sin cambios de credenciales o migraciones existentes |
| AC-06 seguridad | PASS | Mismos allowlists y fixtures sintéticas; XML nuevo sin URI de conexión; pipeline sin imports FastAPI/Starlette |
| AC-07 validación | PASS |1028/0fallos/0errores/0skips;24checks rápidos; packaging/AST/OpenAPI y diff |
| AC-08 aceptación | PASS | R01–R06 del traslado; no certifica nota académica ni operación real |
| AC-09 alcance | PASS | Traslado14módulos, entry points, HTTP adapter, imports/tests, packaging y documentación; sin fuentes originales incluidas |
| AC-10 evidencia | PASS | [checks](etl-relocation-checks.json), [XML](etl-relocation-full-tests.xml), [OpenAPI](etl-relocation-openapi.json), código y hashes actuales |

## 5. Validation commands

Ejecuciones reales sobre copia completa del candidato, sin .env y con la venv
existente como intérprete. El harness añade la nueva ruta de fuentes en la copia
QA; no modifica los adapters históricos del repositorio ni las evidencias previas.

- `python3 /var/folders/gk/8kswhhq94555gy57xn_y2z680000gp/T/hc-bpp-relocation-dhyuvvua/validate.py`:
  PASS/exit0,1028tests en240,82s. PostgreSQL nuevo tmpfs etiquetado, sin volúmenes
  anteriores; migraciones fresh/repeated/empty downgrade-upgrade y seeds PASS.
  Contenedor propio detenido con exit0.
- pytest existente test_business_metrics y calendario ratificado:
  PASS/exit0,24casos. Warning de assert rewrite por import de anyio antes de pytest;
  la suite completa posterior pasa sin ese warning.
- Hooks PEP517 `hatchling.build.build_wheel` y `build_editable`, con bibliotecas
  de build ya presentes en caché local: PASS/exit0. Instalación offline de la
  rueda con `uv pip install --no-deps --target` temporal: PASS/exit0.
  El intento inicial de uv build offline no resolvió el índice de hatchling;
  se utilizaron los hooks de build con la biblioteca cacheada, sin instalar paquetes.
- CLI instalado y comparación OpenAPI contra HEAD desde procesos sin PYTHONPATH
  de fuentes: PASS/exit0; package16módulos y plan2ventanas.
- `podman build --network=none --pull=never --target base -f services/central-api/Dockerfile -t localhost/healthcore-bpp-relocation-base:review .`:
  PASS/exit0, imagen a86a9a9dfd32. No se construyó la imagen completa de producción.
- Export Docker con UV_OFFLINE=1 y comando del Dockerfile: PASS/exit0 tras
  excluir sólo la cabecera generada. Paquetes/hashes idénticos; requirements y
  uv.lock permanecen intactos. La comparación previa fallaba sólo por la línea
  del comando de exportación; se corrigió el Dockerfile, sin cambiar dependencias.
- AST/runtime/tests, rutas protegidas, briefing/hash y `git diff --check`:
  PASS/exit0. Sin lógica de tests debilitada ni controles omitidos.

## 6. Risks

El paquete reutiliza modelos y contratos del runtime central: no es un servicio
independiente. La instalación editable de Hatch incluye un snapshot del paquete
externo; tras modificarlo hay que reinstalar la API con el comando documentado.
El traslado no configura el entorno compartido ni reinicia aplicaciones locales.
Calendario2027, datos sintéticos y gobernanza/retención reales pendientes siguen
como límites previos. El módulo HTTP conserva la ubicación equivalente dentro
services/central-api, sin crear literalmente otro árbol services/reporting.
No se declara build completo de producción, despliegue ni aprobación docente.

## 7. Corrective recommendations

Ninguna corrección técnica pendiente del traslado. Si se desea publicar, revisar
este candidato y autorizar expresamente sus commits/push/PR. No se incluyen el
briefing original, Memory Bank, Rules ni archivos de secretos.

## 8. Final status

**PASS — traslado del ETL implementado y validado para el perfil sintético.**
Publicación Git y operación real separadas de esta revisión.

## Registro autorizado previo a publicación

El desarrollador solicitó expresamente crear los commits, hacer push, crear PR
y fusionar contra main. Rama `refactor/business-performance-etl-location`.
El commit de runtime es `6f4c9c1c3dfbd3d18b67616ee2954fdb71f70754`; el siguiente commit conserva
documentación/evidencias. La PR también incluye ebcd8b8, el ajuste documental
previo pendiente de publicación. Los estados sin commit/push anteriores son
el registro de la revisión inicial, no una limitación de autorización vigente.
Se verificó identidad del código con los hashes de la suite1028; no se repitió
la suite por cambios sólo documentales. Briefing original fuera del staging.
La URL y el resultado de publicación/merge se informan tras ejecutarlos.
