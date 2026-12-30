# Business Performance Pipeline — Production Readiness Report

Fecha: 2026-12-30. **PASS — prototipo sintético local listo para revisión.**
No autorización de piloto/producción ni certificación HIPAA/UK GDPR. Base Git
`48e2fa8`, rama `feature/business-performance-pipeline-production`; sin commits,
push o PR nuevos. Autorización posterior al SDD «adlante», con alcance concreto
registrado en [implementation-authorization](../../docs/specs/business-performance-pipeline-part-03/implementation-authorization.md).

## Alcance implementado

Tres subflows existentes con retornos tipados; paso explícito del recuento a
transformación y del UUID validado a carga. Marker PostgreSQL como prueba de éxito,
sin datasets globales compartidos. Cuatro helpers de fórmula única y cuatro tasks
en kpi_tasks.py, compuestas vía .fn por el cálculo cacheable. Mismos campos, precisión
Decimal, output_hash y comportamiento directo de Parte2. Cache1h/retry/leases/
checkpoint/cancelación y evaluación opcional preservados, sin nueva mejora opcional.

Nueva página Next `/next/reporting` desde app/reporting/page.tsx y feature mensual.
Sólo GET mensual autorizado en proxy, snapshot/tipos actualizados únicamente para
esa lectura. Sin SQL browser ni recálculo JS; cuatro nombres exactos, período UTC,
clínica/país y USD/GBP separados. Loading/404sin publicación/503incompleto o caída/
401/403/422/invalid response y cero real diferenciados; respuestas obsoletas
canceladas por el hook existente. Una respuesta nula también produce estado
de error sin valores estimados, verificado por la suite frontend. Dirección/Cumplimiento con ambos scopes, backend
como autoridad. Se corrigió el espacio del texto visible de marca para que coincida
con su nombre accesible; sin cambiar autenticación.

## Evidencias observadas y resultados reales

Los siguientes son resultados de esta implementación, no los XML históricos de
Parte2. Test counts de distintas ejecuciones no se suman como cobertura única.

| ID | Resultado esperado | Resultado real / evidencia | Estado |
|---|---|---|---|
| EV-U | Suite raízcuatro tasks sin PG/APIs/Prefectserver | Comando literal raíz; 22passed,cero fallos, errores u omisiones; [unit-tests.xml](../../docs/specs/business-performance-pipeline-part-03/unit-tests.xml) | PASS |
| EV-I | Hijos reales, métricas/cache/optional/CLI/reporting/regresión técnica |55passed enfocadas; [integration-tests.xml](../../docs/specs/business-performance-pipeline-part-03/integration-tests.xml) | PASS |
| EV-S | Count/referencia incorrectos no cargan; hijos independientes |3passed PostgreSQL/Prefect; [subflow-contract-tests.xml](../../docs/specs/business-performance-pipeline-part-03/subflow-contract-tests.xml) | PASS |
| EV-R | Regresión completa con todas dependencias sintéticas preparadas |1089passed,cero fallos, errores u omisiones en cluster nuevo limpio; [full-tests.xml](../../docs/specs/business-performance-pipeline-part-03/full-tests.xml) | PASS |
| EV-C | Comando raíz completo con mes anterior UTC real y fuente intacta |Dos invocaciones `python data/pipelines/pipeline.py`,exit0,9 US/3 UK; marker/count/SQL; [cli-evidence.json](../../docs/specs/business-performance-pipeline-part-03/cli-evidence.json) | PASS |
| EV-H | SQL y JSON mismo mes/publicación, cuatro campos por12 clínicas |Oráculos independientes coste21.25para2 clínicas,1.25USD/2.50GBP para restantes; consumo1 y stockout/lote1o0; [dashboard-report.json](../../docs/specs/business-performance-pipeline-part-03/dashboard-report.json) | PASS |
| EV-D | Pantalla desde datos persistidos, roles/scopes, teclado/accesibilidad |3testsChromePASS,direction/compliance y denegaciones403/401; axe0violations y Tab al selector; [E2E](../../docs/specs/business-performance-pipeline-part-03/dashboard-e2e.txt),[captura](../../docs/specs/business-performance-pipeline-part-03/dashboard.png) | PASS |
| EV-J | Frontend existente sin regresión/types/build |91 pruebas Vitest superadas,types:check/typecheck/buildNext16.4.5exit0; logsui-* del expediente | PASS |
| EV-A | API backend y fórmulas de main intactas |47 rutas y 54 operacionesSHA256idéntico9a259d…; sólo nuevo GET mensual en snapshotUI;4comparaciones valores/hashUS/UK/replay; [contract-checks](../../docs/specs/business-performance-pipeline-part-03/contract-checks.json) | PASS |
| EV-P | Protegidos/secretos/fuentes preservados |Sin diff MemoryBank/Rules/env/CI/infra/auth/migraciones/telemetría/analysis; briefing hash intacto; snapshot source antes/después igual; [static](../../docs/specs/business-performance-pipeline-part-03/implementation-static-checks.json) | PASS |
| EV-O | QA no afecta servicios compartidos |API/UI propios detenidos; clusterinicial y final detenidos con verificación directorio; cleanup.json/initial-cleanup.json | PASS |

## Testing y cálculos matemáticos

`tests/pipelines/test_pipeline.py` usa fixtures deterministas en memoria y cuatro
callables decoradas distintas mediante .fn. Blockers detectan conexión de red,
SQLAlchemy o cliente Prefect. No importa fixtures de integración ni requiere DB,
APIs, contenedores/credenciales o servidor Prefect. Conftest resuelve únicamente
rutas existentes de API/data. Matemáticas:10.25+20.50=30.75USD;UK7.50GBP; cantidades9/1
son2eventos y departamentos1+1; dos episodios/lotes distintos y copias canónicas
mantienen2. Malformed inputs,nulos,NaN,float,campos/scope/fechas,duplicados/conflictos,
y vacío sin cobertura fallan. Vacío con control completo da0, sin inventar ratios.

Pruebas PG/Prefect son integración: hijos reales y jerarquía, outputs/hashes/replay,
carga fallida/ACKambiguo/rollback/fencing/cancelación, marker/metadata y cache regional.
La suite completa verifica también los contratos/regresión existentes. El CLI usa
la rueda actual instalada del paquete propio, no mock ni PYTHONPATH de src para
simular una ejecución instalada. PG es16.2, Python3.12.11, Prefect3.9.5; UI Node24.24.0
con instalación temporal de las versiones ya fijadas por el lockfile.

## Aislamiento, comandos y reproducción

Antes de SQL/migraciones se verificó `SHOW data_directory` contra el directorio
propio recién creado; host127.0.0.1,puerto libre y secretos aleatorios con permisos 600 fuera del
repo. Cuatro bases de fixtures más bases únicas para reporting y dashboard; ninguna
DB/volumen de Compose ni configuración.env compartida. Seeds y migraciones existentes
hasta0026, sin nueva revisión. La QA usa configuración test, RAGfalse y settings
privados Prefect; no Cloud. Reinstalación sólo de rueda healthcore-central-api con uv
cached/no-deps; instalaciónUI temporal frozen, sin modificar deps/lock/workspace_modules.

Comandos realmente ejecutados: `python -m pytest tests/pipelines/test_pipeline.py`
y `python data/pipelines/pipeline.py` desde raíz con entorno existente configurado.
El primero no necesita servicios; el segundo exige BPP_COUNTRY/control/PG privado.
`python3 /private/tmp/hc_bpp3_validate.py` para enfocadas, `--prepared --subflows`
para3casos y `--full` sobre cluster nuevo para completa. Harness deshabilita lectura
.env antes de imports, adapta pools legacy con NullPool y no elimina tests/skips.
UI temporal: `pnpm types:check`, `pnpm typecheck`, `pnpm test`, `pnpm build`;
`pnpm exec playwright test reporting.spec.ts` con URLsloopback y fixture privada
HC_REPORTING_QA_FILE. ScriptsQA usados permanecen temporales; setup y requisitos
se describen aquí y en README/pr-draft para repetirlos en un entorno propio.

## Fallos observados y resolución

Se conservan [full-tests-initial.xml](../../docs/specs/business-performance-pipeline-part-03/full-tests-initial.xml)
y [dashboard-e2e-initial.txt](../../docs/specs/business-performance-pipeline-part-03/dashboard-e2e-initial.txt).
La primera completa reutilizó DB tras pruebas enfocadas:13 casos de extracción/
publicación encontraron datos previos en ventanas de fixtures; hubo ademásun fallo
asíncrono de Management. La completa final se ejecutó en otro cluster totalmente
nuevo,sin concurrencia de otras suites,y pasó1089sin cambiar esos componentes.
El primer arnésE2E pasó un separador que no filtró reporting y lanzó toda la suite
con una QA que no preparaba los otros módulos; fallaron varios escenarios ajenos.
Reporting encontró el nombre accesible de marca; se añadió espacio al texto visible
existente. Se corrigió selección,repitió en otra DBlimpia,ytres tests de reporting pasan.
Un intento de preparación repetida chocó con mkdir existente; se corrigió sólo el
arnés. Ninguna prueba se borró ni deshabilitó para obtenerPASS.

## Gates, cobertura y Definition of Done

GATE00 baselinePASS;01diseño/proxy autorizado por «adlante»;02orquestaciónPASS;
03unitariasPASS;04CLI/PGPASS;05reporting/dashboardPASS;06regresión/protecciónPASS;
07documentación,evidencias y revisión preparadasPASS. operaciones Git siguen sin
permiso y no se consideran realizadas. [RTM vigente](../../docs/specs/business-performance-pipeline-part-03/implementation-traceability.md)
relaciona45requisitos/33criterios/27tareas con resultados reales. Cuatro KPI recorren
evento→snapshot→task→destino/marker→GET→proxy→pantalla. Todos los criterios obligatorios
del prototipo están evidenciados; no se aceptaBLOCKEDcomoDONE.

## Validaciones pendientes y limitaciones

Uso real,calendarios operativos/retención/credenciales regionales y revisión Claire/
Gobierno del Dato pendientes; no datos de pacientes ni PHI real/simulada. USD/GBP
no se convierten. UI sólo formatea JSONnumbers,no calcula ni hace roundtrip financiero. La presentación
JavaScript puede perder precisión con importes de gran magnitud; PostgreSQL y API
conservan Decimal/JSONexactos.
Prefect es local,jerarquía temporal y metadata durable existentes; caída totalPG
puede dejar diagnóstico pendiente. Scheduler/revisiones avanzadas conservan2027;
manualUTCactual ya ratificado sin ampliar calendarios. No promoción/deploy compartido.
Remoto vivo no verificado porDNSduranteSDD; no fetch/pull/operaciones Git realizadas.
Manualscreenreader/zoom exhaustivo no se declara ejecutado;axe/teclado/captura sí.

## Entrega

[PRdraft](../../docs/specs/business-performance-pipeline-part-03/pull-request-draft.md)
preparado con mensaje exigido y evidencias. Sin commits/push/PR/merge/comunicación
a terceros. pipeline.py está preservado en el árbol; briefing original sin seguimiento
fuera del staging. Revisión final con validate-delivery en el expediente; permisos
Git deben darse sobre el diff concreto, no inferirse del avance de implementación.

## Publicación Git autorizada posteriormente

Después de validar este prototipo, el desarrollador autorizó commits, push y PR
contra main. El [registro](../../docs/specs/business-performance-pipeline-part-03/git-authorization.md)
actualiza ese permiso, conservando como historia las declaraciones anteriores.
No autoriza merge ni producción; las evidencias técnicas permanecen iguales.
