# Revisión del incremento y cumplimiento del proyecto

Fecha2026-12-15. Tarea: realizar el paso1 — revisar y separar cambios — y validar los requisitos del proyecto. Rama `feature/telemetry-http-receipt`; HEAD `de9457e24120e1fbc091c11383c3aa6526f53063`. No se crean commits, se modifica el índice del proyecto ni se publica un PR en esta revisión.

## Resultado principal

**PASS para los requisitos técnicos y el SDD vigente con las excepciones aprobadas por el propietario.** El requisito del bodyHTTP de tres campos ya se cumple. **Entrega completa: NOT_READY**, porque el incremento funcional sigue sin commits/push/PR propio; el PR#2fusionado describe la entrega anterior. Esto no es un fallo de implementación ni de las pruebas.

Las cláusulas literales Supabase, model_validate y cero cambiosfrontend se cumplen mediante las adaptaciones expresamente aprobadas, no literalmente: PostgreSQL nativo, TypeAdapter sobre elmodelo original ycliente compatible. No se altera esta distinción ni se atribuye una aprobación externa no documentada.

## Paso1: separación verificable

| Capa | Estado / referencia | Alcance |
| --- | --- | --- |
| Almacenamiento histórico | Baseline5b7f17b→tip42b7344, integrado enmain3208eaa mediantePR#2 | Sin cambiosfrontend del ejercicio histórico |
| Auditoría/documentación publicada | Commitsdcdc9d3 yde9457e; nointegrados enmain | Base documental de la rama actual, no modificación funcional nueva |
| Origen Next previo | [Parche original](../next-origin-proposal-2026-12-15.patch),8rutas | Config/origen/runtime ytests/README; preexistía al incrementoHTTP |
| Incremento HTTP nuevo | [Parche separado](http-receipt-only.patch),22rutasmodificadas+6archivosnuevos | ModeloHTTP/router/cliente/tests/OpenAPI/tipos/docs y evidencia propia |

La separación se hizo en un repositorio temporal sin commits: se reconstruyeron los archivos de HEAD, se aplicó el parche Next original y se verificaron sus hashes contra el snapshot previo al incremento. Desde esa base se obtuvo el diff HTTP, excluyendo los cambios previos de runtime.js, runtime.test.mjs, configroute ysu nuevo test. El parche HTTP se verificó en sentido inverso y directo, comparando bytes con el checkout actual. El índice real permanece vacío.

Cuatro README pertenecen a ambas fases: el parche HTTP contiene únicamente sus añadidos nuevos, no atribuye las correcciones de origen al cambio de contadores. Datos/archivos detallados en [change-separation.json](change-separation.json). El parche se aplica sobre la base reconstruida que ya contiene el incrementoNext; no se anuncia como aplicable directamente a main sin sus antecedentes. Los archivos de revisión actuales, incluido este informe yproject-validation-live.json, son material nuevo de auditoría y no están dentro del parche de implementación generado anteriormente.

No se han cambiado ramas, hecho rebase o eliminado modificaciones. Antes de preparar un PR contra main habrá que declarar sus capas: la rama actual ya parte de los dos commits documentales publicados, y los incrementos Next/HTTP deben conservar responsabilidades separadas.

## Matriz de requisitos originales y adaptados

| Requisito | Resultado | Evidencia verificable |
| --- | --- | --- |
| Tabla con8columnas/tipos/defaults | PASS enPostgreSQL aprobado | Migración0014/modelo; test_real_schema_types_indexes_defaults_constraints_and_pool; consultaSQLactual8columnas |
| Índices timestamp/event_type/GINtags | PASS | pg_indexesactual:3índicesexigidos+PK; JUnitSQLreal |
| Sin lógica UPDATE/DELETE | PASS deaplicación | No rutasmutables; test_no_telemetry_update_delete_routes_and_separate_public_receipt. OwnerDBconservaprivilegios, límite explícito |
| Envelopecrudo `{events:[...]}` | PASS | EventIngress list[Any], no list[TelemetryEvent] delbody; testsHTTP/envelope |
| Validación por evento ymodelo intacto | PASS conTypeAdapteraprobado | validation.py yschemas.pyintactos; hashesdelmodelo y3catálogos1.3.0igualesalbaseline |
| Inválidos rechazados individualmente | PASS | HTTP/SQL5/5/0,5/3/2,4/0/4; securitymismatch conserva403global |
| Una operaciónbulk porlote | PASS | insert(TelemetryRecord).values(rows), unaexecute; spy ySQLreal deJUnit |
| Respuesta received/stored/rejected | PASS literal delbody | NuevoModelo/router; E2E yactivaciónactualHTTP5/3/2; OpenAPIactivoexactotrescampos |
| Commitantesdeconfirmarstored/errorseguro | PASS | store_rows/store_batchintactos; testscommit/rollback/erroresreales503,sinfalsoéxito |
| Compatibilidadfrontend | PASS conexcepciónautorizada | Node90:ACKlegacy/3campos/invariantes/malformados/mixtos/sinretry; Chromeantesy despuésdelbackend |
| Eventosnegocio/técnicos poblados | PASS | E2Ein/out201/201,saldo4,inbound/outbound ysession/navigation; SQLindependiente |
| Tagsallowlist/dimensiones | PASS delmapeodocumentado |39proyecciones probadas;jurisdiction/environment ycamposespecíficos; metadata mínima,UTC,valueDecimal; timing.valueencolumna, explicitadoenplan |
| Mapping en telemetry-plan.md | PASS | SecciónPostgreSQL1.3.0 yactualizaciónposteriorHTTP,referenciasADR/mapping; no altera catálogo |
| Supabase | DESVIACIÓNARQUITECTÓNICAAPROBADA | Decisiónexpresadelpropietario, ADR-001; infraestructuraPGexistente |
| Model.model_validate literal | ADAPTACIÓNTÉCNICAAPROBADA | Aprobación delpropietario y equivalencia deTypeAdapter sobreuniónoriginal |
| Frontend cero líneas | EXCEPCIÓNAPROBADA paraestenuevoincremento | Restricción original incompatible conACK3; propietario autorizó adaptacióncliente. Históricoalmacenamiento síteníacero cambiosfrontend |
| EntregaPRcontra main/título/evidencias | PENDIENTE para elincrementoactual | PR#2tienetítuloexacto/capturashistóricas,pero no contiene estecódigo; nohaynuevoPRni commitsfuncionales |

Las capturas históricas PostgreSQL muestranmásdecincofilas,técnicos yincident_transitioned de negocio. La evidencia nueva contiene elJSONreal de trescontadores ySQLdelmixto; las entradas/salidas pertenecen a la baseE2Eaislada. El futuroPRdebe incorporar esasfuentes yprocedencias, no describirlascomo datos de una única ejecución/base.

## Criterios del SDD y Definition of Done

AC-STO-01: referencias/baselines separados; la revisiónnoautoriza publicación. AC-STO-02: esquema/índices verificados. AC-STO-03: cuerpos3campos yfilas correctos. AC-STO-04: envelope/permisos/contexto conservados. AC-STO-05: bulk/commit/rollback correctos. AC-STO-06: mapping/allowlist/UTC/value correctos. AC-STO-07: inmutabilidadaplicación ylimitaciónowner separadas. AC-STO-08: modeloconservado yfrontend autorizado compatible. AC-STO-09: E2Enegocio/técnico. AC-STO-10:849backend/90Node/78Next ytipos/buildpasaron. AC-STO-11: documentación/evidencia localcompleta; publicación funcionaltodavíapendiente.

LaDoD del alcance técnico local está satisfecha con evidencia. LaDoD de la entrega remota no se considera terminada: faltan los pasos de publicación/revisión/fusión expresamente autorizados cuando correspondan. No se ejecutan esos pasos dentro de este encargo.

## Controles validate-delivery AC-01–AC-10

| Control | Resultado / método |
| --- | --- |
| AC-01 contexto | PASS: cincofuentes obligatoriasleídas enorden;índices/Rules/conventions/README yskill |
| AC-02 negocio | PASS: HealthCore,sintéticos,dimensionesautorizadas;sinpromoveruso clínico |
| AC-03 arquitectura | PASS: APIcentral ybackofficeexistentes;sinapps/dependencias nuevas |
| AC-04 Rules | PASS:01/07/09 activas,02/03/08 pertinentes;Rules/MemoryBankintactos |
| AC-05 protegidos | PASS: contrato/frontend autorizados; modelooriginal/env/infra/migraciones no modificados |
| AC-06 secretos/PHI | PASS: revisión ypatronesdecredencialesreales; sólo fixtures/telemetría sintética, sincredenciales exportadas |
| AC-07 validación | PASS técnico: artefactos849/90/78/tipos/build yE2E verificables,hashescorrectos; no se inventa nuevareejecución desuites |
| AC-08 criterios | PASS técnico; pendiente elcriteriodepublicación delproyecto completo |
| AC-09 diff | PASS: separación8vs22+6,solapamientodeREADMEexplicado;índicedelproyecto intacto |
| AC-10 evidencia | PASS: hashes,JUnit/casosconcretos,SQL,OpenAPI/client activos yreferenciasGit; limitaciones explícitas |

## Comprobaciones de esta revisión

- Repositorio temporal: aplicar parche Next, comprobarhashespreincremento ygenerar/verificarparcheHTTP enambossentidos: exit0. No commit enrepositorio temporal oreal.
- ElementTree/JSON/hashes:849testcases,90storageincluidos,no failure/error/skipped; casosHTTP5/0,3/2,0/4,bulk/schema/rollbackpresentes; hashesde3evidenciasiguales: exit0.
- Backend/Node/Next completos: **no repetidos enesta revisión**, porque no cambiócódigo yya pasaron. No se confunde inspección deJUnit con ejecucióndepytest. Se verifican los resultados previos y sus intentos iniciales fallidos/resueltos documentados.
- GET/OpenAPI/cliente/salud activos: respuesta referidaaTelemetryStorageReceipt,required3claves/extraForbidden; JSservidohashigualalcheckout; APIyNextHTTP200. Primer intento de socket local fue impedido por elsandbox; consulta de sololectura con permisos adecuados pasó.
- PostgreSQL: BEGINREADONLY/ROLLBACK,8columnas,3índices+PK yhead0014; no se envían nuevoseventos ni se muta negocio. [Resultado actual](project-validation-live.json).
- Backendactivo: hashesderouter.py/storage_schemas.pyigualesalasfuentesrevisadas. gitdiff--check ystagingvacío: exit0.

## Riesgos y cierre

Sin defectofuncionalnuevo confirmado. Se conservan riesgos de respuestasperdidas/deduplicaciónfueraalcance,ownerDBconprivilegios yclientesantiguosrequierenrecarga. Retención/PHI/producción siguen fueradeldesarrollosintético aprobado; no se atribuye revisiónregulatoria aesta auditoría.

Recomendación: usar losparches/separación para preparar commits coherentes yPRnuevo cuando se autorice; incluirJSONreal5/3/2,evidenciasnegocio/técnico,capturas yexcepciones. No hacefalta reimplementar almacenamiento ni repetirpruebascompletas sin nuevos cambios.

**Final status validate-delivery para la entrega completa: FAIL**, exclusivamente por requisitos depublicación aúnno satisfechos. **Resultado técnico y delpaso1: PASS conlasexcepcionesaprobadas.** No se declara «todoterminado» antesdepublicar/revisar elfuturoPR.
