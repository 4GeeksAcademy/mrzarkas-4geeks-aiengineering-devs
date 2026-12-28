# Revisión de entrega — contrato normalizado y revisiones sintéticas

## 1. Task
Continuación deT08/T13: corregir la tabla mensual y aceptar revisiones explícitas sin alterar el origen. El desarrollador pidió «continua» tras identificar la desviación; ratificó después «Autorizar la política de revisiones explícitas por hash». Alcance/criterios: schema-normalization-plan.md y source-revisions-plan.md. Sólo prototipo local sintético.

## 2. Change reference
Rama feature/business-performance-pipeline-design, HEADb5d0fd3. Código y evidencia locales sin commit/push. Nueva0024;0019–0023intactas. No se aplica ninguna migración a una base compartida.

## 3. Files inspected
Contexto obligatorio en orden, Memory Bank/Rules/conventions/README/skill validate-delivery y Git. Código de modelos, publisher, métricas, backfill, cierre/origen, nuevas revisiones, todos los tests y XML; política/ratificación y briefing original. Snapshot previo de107archivos y comparación final. Cambios de producto:0024,models/publication/metrics/backfill/source_closure,source_revision_models/source_revisions. QA:reporting_test_database y tests de esquema/revisiones/retry. README bilingües/SDD,planes,ratificación,checks yXMLnuevos.

## 4. Acceptance matrix

| Criterio | Estado | Evidencia |
|---|---|---|
| SC01 diez columnas/TEXT/UNIQUE | PASS | SQLreal information_schema tras0024 y publisher con linaje separado |
| SC02 copia poblada/UUID/métricas/linaje | PASS | Base0023con extracción/transformation reales; copia del mismoUUID y recuperación del mismo marker |
| SC03 replay/nueva publicación | PASS | Markeroriginal recuperado, generación2 yUUIDconservado; tabla_legacy permanece igual |
| SC04 publisher activo | PASS | Migración rechazada con14columnas intactas; trasrelease pasa |
| SC05 downgrade/roundtrip | PASS | Populado se rechaza sin pérdida; fresh/upgrade/repeated/emptydowngrade/upgrade en suite |
| SC06 regresión/protegidos | PASS |1.000tests/0fallos/0skips y guards; migraciones anteriores/contratos/fuentes preservados |
| SR01 ambos grupos/origen intacto | PASS | Corrección de coste+mes y coste+clínicaUS; antiguo0/nuevo30, RawInventory/Telemetry idénticos |
| SR02 cadena/replay | PASS | Sucesorhash explícito a35, nueva versión y replay;sinlast-write-wins |
| SR03 invalidaciones | PASS | Hash,clínica extranjera,coste incoherente,mes faltante ->Incomplete/última válida conservada |
| SR04 fuente nueva | PASS | Appendposterioralancacanonical bloquea revisión; no se cambia fuente al procesar |
| SR05 compatibilidad/precisión | PASS | ControlsinrevisionesJSONigual; float/NaN/precisión/campos no ratificados rechazados |
| SR06 suite/scope | PASS |24enfocados,1.000full;93archivos previos ajenos intactos;Scopeysecretcheck |

| AC validate-delivery | Estado | Método / evidencia |
|---|---|---|
| AC-01 contexto | PASS | Fuentes obligatorias/Rules/README consultadas |
| AC-02 negocio | PASS | CuatroKPI,grano/monedas/tabla; revisiones ratificadas sólo sintéticas,sinPHI |
| AC-03 arquitectura | PASS | APIcentral/app.reporting existente; sin servicios/dependencias nuevos |
| AC-04 Rules | PASS | SDD,uv,bilingüe; Rules/Memory intactos |
| AC-05 autorizaciones | PASS | Continuación del esquema preservando datos y ratificación de nueva política; sin operación compartida/despliegue |
| AC-06 secretos/PHI | PASS | Whitelists/UUID/digests/control; sin Patient/clinicaljoins ni credenciales en evidencia; source/region invariant |
| AC-07 validaciones | PASS |24enfocados y1.000full94.901s/0skips; AST/JSON/XML/diffguard |
| AC-08 criterios | PASS del incremento | SC01–06/SR01–06verificados; no se declaraParte2entera terminada |
| AC-09 alcance | PASS | Guard de107archivos,93ajenos preservados; HEAD/stagingintactos; nuevasrutasHTTPno |
| AC-10 evidencia | PASS | SHAs/código/XML/ratificación; diez casos del fullcomo subconjunto, no otra ejecución |

## 5. Validation commands and results

- qa/start_database.py + qa/run_validation.py <estado_privado> --schema-contract, checkout aislado:16PASS9.17s (esquema2/publicación14).
- Selector --schema-corrections en copia aislada:24PASS17.17s inicialmente; conlimpiezaQA24PASS18.21s. Cambios de precisión/controles incluidos en ejecución final.
- Mismo runner --full, basefresh diferente y código final:1.000PASS94.91s,0skips. schema-revisions-tests.xml contiene diez casos derivados del full, no otra ejecución.
- Fresh/repeated/0013→head/downgrade vacío→head yseeds:PASS dentro del contenedor tmpfs propio.
- Guard107archivos/AST/diffcheck/secretpatterns:PASS; no se altera análisis/reporte técnico,eventcontracts,auth,env,CI,migraciones previas o briefing.

La primera suitefull perdió PostgreSQL durante CREATE DATABASE de otra prueba;110fallos/890pasados por pérdida de conexión quedan como evidencia fallida histórica. No se presenta comoPASS. El helper se corrigió para disponer y eliminar sólo bases generadas registradas, con prefijoUUID/loopback; nunca usaDROPconbasecompartida niFORCE. Así se evita su acumulación yla suite final pasa. No se cambió código de telemetría ni assertions para ocultar el fallo. Los contenedores tmpfs propios se detuvieron; datos/volúmenes previos intactos.

## 6. Risks and limits
Después de aplicar0024enunentornoautorizado, la tabla activa tiene diez columnas; el archivo_legacy conserva la versión previa ynoesdestino delpublisher. Los datos originales no se eliminan; downgrade poblado requiere decisión separada yse rechaza. No se aplica al entorno compartido por esta entrega.

La política ratificada no incluyeanulación,refund,FX,cambio de cantidad/tipo/país ni escritura de fuentes. Una fuente nueva exige ancla/controles actualizados; cadena incorrecta/missingcoverage permaneceIncomplete. Cada mes publica atómicamente; no se promete atomicidad entre meses. Calendario2027/heartbeat/operación/matriz finalT16/cierreGitT17/Parte3y gobernanza real siguen pendientes. El archivo legado yretención requieren disposición futura antes de uso real; no hayaprobación de Claire,PHIreal,piloto/producción oCloud.

## 7. Corrective recommendations
Continuar conT14yT16sin tocar el reporte técnico: observabilidad/heartbeat/calendario soportado ymatriz de doce escenarios. Revisar el candidato final yseparar commits autorizados enT17. No equiparar1.000testscon cierre académico deParte2ni aplicar migraciones compartidas por inferencia.

## 8. Final status
PASS para el incremento sintético de contrato normalizado/revisiones ratificadas. Código/evidencia sin commit/push; Parte2no declarada completa ni producción autorizada.
