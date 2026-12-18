## 2026-12-18 — cierre autorizado de Prefect y scheduler

«si autorizo» permite la comprobación adicional previamente bloqueada. Primer
guard1FAIL mostró fallo real del worker: último intento conservaba Completed pese
a ausencia de marker. Añadida una línea de fallback Failed/RUN_FAILED en jobs.py;
XML inicial conservado. Guard dirigido1PASS/1.27s. Primera regresión983:982PASS y
1FAIL en captura existenteManagement; XML preservado. Su comprobación dirigida con
perfilfull pasa1/1.53s sin modificar el productor; selector QA añadido para aislarla.
Contenedores anteriores detenidos antes de repetir en PostgreSQLtmpfs fresco.
Regresión final983PASS/0skips57.29s, incluidos7casos Prefect/guard. Hash/AST/JSON/
diffcheck y revisión validate-delivery PASS; informes/manifest actualizados y
recursos temporales cerrados. No commits/push/PR/despliegue ni cambios protegidos
fuera de la corrección necesaria del worker aprobado. Riesgo de captura100ms de
Management documentado para seguimiento separado; no se desactivan controles.

##2026-12-17 — Prefect y scheduler local sintético

Continuación expresa del paso Prefect/monthly. Dependencia uv3.9.5, tres tasks
UUID-only y runner opt-in local; calendario/dos meses/identidad durable y worker
sin bypass de scheduled. Referencia/hash ratificados intactos. Initial sintaxis
corregida y focused6PASS; initialfull2fallos corregidos(SecretStr y fixture),
fullfinal982PASS/0skips55.63s con PostgreSQLtmpfs/basededicada/Prefectserverlocal.
Resultados iniciales XML preservados;6finales derivados del full. uv lock/frozen
sync/offline y117compatibles/CLI May/2028blocked/AST/diff/hashPASS.

Una prueba adicional manual-vs-scheduler/falseCompleted y selector QA se añadieron
tras full; no producto alterado. NOT RUN por revisión automática: desconexión
content_filter; reintento rechazado con instrucción guidance. No workaround;
pregunta explícita al usuario y revisión BLOCKED,983no se declara.

# Registro de ejecución

## APIreporting/manual durable — 2026-12-17

«continua» alpaso deendpoints/status/manual: contexto/Rules/Git/contratos/matriz
consultados,plan antescódigo. Authya soportajurisdiction_ids: política localread
direction/complianceconUSUK,statuscuatroRoles enámbito,runtech/admin/backfilladmin.
SinJWT/CAPglobal/cors/ingress/deps/env/CIcambios. Rutas3+poll conDTOexacto/Decimal
numérico, commonMonth snapshotRO, noGETETL, inputs/logs privados/erroresfijos/no-store.
0023requests/servercontrols;202trascommit,key/hash/carrera409activa; workerlifespan
SKIPLOCKED/token/retries/recovery usa controlserverregistered (sinHTTPwrite/clock),
extract/transform/pub ->Completedconfirmado. NocontrolIncomplete, nomedidas0fabricadas.

Enfocada12PASS4.81s;full975PASS49.17s; añadidoregistrationAckLostrealcommit,
full976PASS0skips49.26s incluye16HTTP/worker. Ajustefinal replaylookupantesventana
nueva,focused1PASS1.70s trasespirarventana sin nuevorun. Sinfallosde tests. Body/
scope/defaultCommon/partial503/Uuid404/JSONgrande.microprecision/recovery/logPASS.
0023fresh/repeated/emptyroundtripPASS. Contract4paths54ops exportado sinDB/envsecrets.
Guard auth/fuente/previas/uis/deps/briefing/perfil aprobado/ASTJSON/diffcheckPASS,
stagingvacío. Trescontainers tmpfs cerrados sinvolúmenes. Validate-deliveryPASS
syntheticAPI; sincommit/push/PR/deploy/Prefect/schedule niaprobaciónreal/SSO.

## Publicación mensual atómica/fencing — 2026-12-17

«continua» al paso propuesto: contexto/Rules/Git/briefing/diseño/staging leídos,
plan previo. Nueva0022 destinoexacto + lease/publication/state. Publisher interno
app/reporting,scanssourceROfresh bajo lease/CASclockDB/token,locksFORUPDATE dewindow/
state,upsertReplaceUUIDpreservado y commit único destino/markerCompleted/generación.
Rootcheckpointsimmutable; markerpruebaCommitted. ReaderREPEATABLE READ todoelmes
verificado,sinPartialpack/USDGBPsum. Changed/oldsource/expiry/token/scope/roster
rechazan; no DELETE/backfillmulti/Prefect/endpoints/grants.

Primera enfocada11PASS4.98s. Ampliadas3 deIncomplete/lectorconcurrente/destCorrupt,
fullfinal960PASS0skips42.03s incluye14cases. Retry/mismaUUID/generaciones/uuidtarget,
CASexpire/recover/renew/release/stalewriter,SourceChangeRevision,rollback/ACKreal,
namespace/catálogoconflict eIntegrityPASS.0022fresh/repeated/emptyroundtripPASS.
Sinfallos de tests ni controlsdesactivados. Fuente/previas/uis/deps/briefing/perfil
aprobado porhash intactos; ASTJSON/diffcheckPASS,stagingvacío. DoscontainersQA tmpfs
detenidos,sinvolúmenes existentes. Validate-deliveryPASS delsintético; sincommit/
push/PR/deploy niaprobaciónreal/packinternacionaloperativo. SiguienteAPIreporting.

## Transformación y staging de cuatro KPI — 2026-12-17

«continua» al cálculo: contexto/Rules/Git/briefing/staging consultados; plan antes
del código. Funciones puras app/reporting/metrics, IO separado transformation,
nueva0021 checkpoint/salidas porrun/version. SUMcosteDecimal, COUNTconsumos únicos
con departamentos reconciliados, DISTINCTepisodios/lotes, cero sólo cubierto,
dedup/conflicto/hash/ámbito/calidad/sourceMoneyBound/INTEGER explícitos. Sin source
write ni cálculo desdecatálogo mutable, ni Completed/publicación/Prefect/endpoints.

Primera enfocada28PASS/1FAIL2.31s: fixtureextrema no usaba textoMoneycanónico del
extractor; INPUT_INVALID correcto. Conservado XMLtransformation-initial-tests.
Corregida fixture con normalizadorreal, sin relajar validación;23purePASS0.98s,
valorgrande+.000001 exacto conDecimalContext9. Ampliadas pruebasLOTProductConflict/
INTEGER real. Full final946PASS0skips38.91s incluye23pure+8PG. Stagingrace/replay/
restart/rollback/ACKperdido/coveredZero/hashCorrupt PASS. Upgrade0021fresh/repeat/
roundtripvacíoPASS. GoldenJSON30.75USD/7.5GBP/consumos2/episodio1/lote1 generado
conenvfileNone/noDB, sinPHI. Fuente/telemetría técnica/migracionesprevias/uis/deps/
briefing/perfil aprobadosporhashintactos. DoscontenedoresQA tmpfs detenidos sin
volúmenes. Revisiónvalidate-deliveryPASS del incremento; sin stagingGit/commit/
push/PR/deploy ni ETLcompleto/producción.

## Extracción y staging de entradas — 2026-12-17

«continua» tras manifiesto: contexto/Rules/Git/diseño consultados; plan previo de
incremento sin transformación/publicación/Prefect/endpoints/grants. Adaptador IO
app/reporting, paquete app instalado sin imports hacks; nueva0020 auxiliares
reporting.pipeline_runs/inputs. Cierre y entradas en mismo snapshot READ ONLY
REPEATABLE READ; writer commit de corrida/manifiesto/todaslasentradas. Incomplete
no stages usableinputs; Extracted sólocheckpoint, no Completed. UUID arbitradoPG,
replay parametrizado, hashes/receipt-source/gate verificados y generaciones previas
intactas. Comparación entre snapshots verificados detecta grupos afectados.

Enfocada inicial7PASS2.39s. Primer full914PASS/1FAIL37.43s: nueva fixture intentaba
UPDATE del histórico Inventory inmutable; trigger real lo rechazó. Conservado XML
extraction-initial-regression; no desactivar protección ni borrar hechos. Corrección
golden de comparación pura sobre snapshots verificados, más nuevaentrada real PG.
Full final915PASS0skips43.15s incluye8casos actuales. Atomicrollback/ACK perdido,
race/restart, scope/calidad/hashcorrupto y snapshotconcurrente PASS. Migraciones0020
fresh/repeated/roundtrip vacío PASS. Guard originalperfil/ejercicios/migracionesprevias/
uis/briefing, ASTJSON/diffcheckPASS. Tres instanciasQA tmpfs sinvolúmenes existentes,
detenidas alfinal. Revisiónvalidate-deliveryPASS del incremento sintético; sin
commits/push/PR/deploy ni ETLcompleto/aprobaciónreal.

## Manifiesto interno de cierre — 2026-12-17

Tras «continua», contexto obligatorio/Rules/Git/contrato consultados; plan de
incremento antes del código. Evaluador regional con atestaciones explícitas de
fixtures, catálogo y denominadores independientes; missingcontrol no certifica0.
READ ONLY REPEATABLE READ sobre fuentes/receipts/outbox; no carga actor/reason/
message/rawtags. Reconciliación de cuatro fuentes, dedup semántica, costes/monedas,
departamentos/episodios/lotes, pendientes y ventana2meses/manualbackfill. Nueva0019
persiste generaciones sin actualizar fuentes ni publicar KPI. Sin endpoint/caller
programado/dependencia/grant/ETL; fuente de cobertura real pendiente.

Primera enfocada6PASS1.93s. Ampliada prueba concurrente y metadata incompleta:
full906PASS0skips34.71s. Ajustada exclusivamente fixture de receipt tardío a reloj
March2027 frente a hechosJan2027, sin alterar host/dominio: enfocada8PASS1.89s en
otraDBvacía. Añadido ACK perdido tras commit real:1PASS0.97s, misma fila recuperada;
código productivo sin cambios tras full. Sin fallos de tests ni pruebas omitidas.
Upgradefresh/repeat/down-up vacío0019PASS. Tres contenedores tmpfs separados,
sinvolúmenes existentes; detenidos al cerrar. Ejercicios/hashperfil/AST/JSON/diffcheck
PASS, stagingvacío. README bilingüe y revisión validate-delivery PASS del alcance
sintético. No BPPcompleto ni aprobación real/Claire/producción.

2026-12-16, Europe/Madrid. Contexto/fuentes/Rules y originales en orden; Git e historia, fetch0/0, rama existente6328b4a. Baseline849 PASS sin skips, 19.12s. SDD creado antes de código. Pandas2.3.3 añadido con uv0.8.22 temporal, lock/export sincronizados.

Implementados0015, ledger, idempotencia/receipt, analysis/report. Primera ejecución enfocada95 PASS/1 FAIL: fixture usaba rutas /health frente a enum health; corregida sin alterar contrato. Segunda96 PASS. Reejecución posterior97 PASS/1 FAIL por reutilizar intervalo con datos append-only anteriores; se aisló la ventana sin borrar eventos. Final98 PASS,1.96s. No son fallos del producto ocultados ni tests desactivados.

Primera regresión completa855 PASS,20.88s. Revisión agregó GIN para búsqueda de históricos y dos pruebas: commit ambiguo/solapamiento y permisos/rollbackledger. Regresión final en tercera base nueva:857 PASS,18.88s,0 fallos/skips. Node90 PASS.

HTTP real: arnés inicial falló al serializar Decimal del saldo; conversión exacta int del contador corregida en arnés. Ejecución final PASS:104 técnicos, dos movimientos y saldo4, una entrada/una salida persistidas, batch20/replay20 sin nueva fila y mixto3/1/2. Upgrade0014→0015 con un histórico conservó fila y8 columnas, ledger vacío sin fechas inventadas. Uvicorn temporal cerrado.

No browser/DevTools nuevo, sin despliegue/config compartida ni datos reales. Sólo DBtmpfs etiquetadas. Diferencias de nombres/coste/departamento/caducidad, calendario/gobernanza, lotevacío y ruta literal quedan abiertas. Sin modificaciones de originales, MemoryBank,Rules,env,CI,migraciones anteriores; sin commits/push/PR.

## Continuación tras aprobación

Usuario «apruebo, continua»: D01/extensiones y propuesta30d/flagmensual, empty200 y ubicación de análisis ratificados para proyecto.0016 añade sólo columnas nullable, sin backfill. Cinco hechos servidor1.4, perfiles cerrados y metadata en índice1.3, preservando definiciones legacy; SourceModel1.3 no renumerado ni ampliado. Coste exactoDecimal con precisión50 y snapshots de categoría/fecha/departamento/proveedor.

Primera regresión862 PASS/1 FAIL: pérdida de un productor legacy bajo carga; cuotas de suministro separadas y worker único que cede a trabajoslegacy. Regresión tras ajuste863 PASS. Ajuste posterior de precisión en límites añade1test:864 PASS/0skips,20.93s. Enfocadas finales105 PASS,2.85–3.02s; Node90 PASS; frontend78 PASS; typecheck/types:checkPASS. Ningún test eliminado/desactivado; el casoempty antes inválido ahora cubre200/0/0/0.

Bindings nativos macOS faltantes se prepararon temporalmente con versiones ya bloqueadas, sin eliminar node_modules ni actualizar dependencias. Next dev emitió un aviso real de actualización de seguridad y se reintentó el mismo arranque una vez en una copia temporal, sin ejecutar upgrade. Archivadas fuera del repo instrucciones AGENTS generadas por ese primer arranque y restaurado next-env generado; ningún AGENTS existente modificado.

E2E inicial mostró que Next nativo no posee las rutasNginx de telemetría; se sincronizaron assets y se reenviaron sólo esas dos rutas al APIreal con Playwright, sin stub ni datos inventados. Chrome detectó pérdida de navegación por reconstruir servicio al cambiar área: adaptadorNext conserva una conexión por sesión y normaliza basePath. E2E finalPASS,1test/11.3s: UI creó artículo/lote, compra21.25USD, consumo9 y stock1, rechazo directo;22navegaciones/20eventos técnicos200/received=stored, cinco canónicos comprobados porSQL. Credenciales sólo memoria, sin traces/capturas ni logs.

Upgrade poblado0015→0016 PASS con artículo/lote/movimiento legado: conserva cantidad5, metadata nuevaNULL y8columnas de telemetría. Se conservan fuentes originales/MemoryBank/Rules/env/CI y migraciones antiguas. Sin Prefect/ETL/reporting, servicios compartidos ni datos reales.

## Continuación: cobertura y seguridad

Consultado de nuevo contexto obligatorio, Rules, convenciones, README y Git.
Conciliador de sólo lectura con snapshot regional y contadores, sin endpoint ni
nuevo almacenamiento. Primer test105:103PASS/2FAIL porque se sustituyó el símbolo
original de capture pero el router había importado su alias; se corrigió la inyección
al alias del router. Posterior105PASS; añadidos casos de legacy incompleto y ámbito
inválido. Regresión completa865PASS/0skips20.89s; tras limitar SELECT a campos
necesarios, enfocadas106PASS/0skips2.99s. No se eliminaron pruebas.

HTTP real y SQL de sólo lectura --coverage:PASS, dos hechos legacy capturados pero
incompletos; país sin hechos se marca NO_SOURCE_FACTS y globalUNPROVEN.

Audit público del lockfile actual:10advisories (8moderate,1high,1critical). En copia
temporal sin env se preparó Next16.4.5 y updatestransitivas; Vitepeer conservó8.3.5
y override produjo conflictos, por lo que se descartó y se fijó vite8.3.7 como dev
explícita. Final audit0,78tests,types/typecheck/buildPASS. Instalación congelada
sobre la misma copia abortó por intención de recrear módulos sinTTY; no se forzó.
Otra carpeta limpia, instalación congelada offline finalPASS con paquetes cacheados.
Parche y logs entregados; package/lock del repositorio permanecen intactos.
Sin upgradeautomático, commits, push, PR, despliegue, ETL ni cambios protegidos extra.

Verificación final:106PASS3.11s tras comprobar país/schema y enlace ledger-eventId.
Parche de seguridad gitapply--checkPASS, sinaplicar. AST/JSON/fences/hashoriginales,
definicioneslegacy y patronessecretosPASS. Cerrado el único contenedorPG nuevo
tras verificarlabel y sinvolúmenes. Revisión final2026-12-17Europe/Madrid.

## Aplicación aprobada de seguridad — 2026-12-17

Usuario «aprobado» autoriza el parche concreto de dependencias. Contexto obligatorio,
Rules/convenciones/README/Git consultados otra vez. Aplicados sólo package/lock del
backoffice conforme al parche preparado. QA admite módulos externos verificados por
versión; build usa una copia temporal con módulos internos para Turbopack.
Primerbuild falló por symlinkexterno: corrección de arnés, sin cambios al producto;
buildfinalPASS. Audit0advisories,78tests,types/typecheck,instalación congelada limpia
PASS. Chrome1test11.8s,20eventos técnicos, cinco canónicos/SQL y --coveragePASS.
API de dominio intacta;865/106backend anteriores conservados, no repetidos por una
actualización de dependenciasfrontend. Sin pruebas desactivadas. README bilingües
actualizados; sin deployment/commits/push/PR ni cambio de módulos preexistentes.

Revisión final validate-delivery:PASS del alcance de seguridad aprobado. Diffcheck/reversepatchcheck/AST/JSON/hashoriginales/patronesPASS; sourcechecks actuales incluyen aplicación autorizada. Contenedor nuevo cerrado; sin staging/commits/push/PR ni servidoresQA activos.

## Outbox transaccional — continuación explícita 2026-12-17

Usuario «contninua» al siguiente paso concreto de captura transaccional/publicación
/reintentos y pruebas. Planoutbox antes de código; contexto/Rules/Git/README consultados.
Nueva0017, snapshots1.4/identidades, enqueue en transacción y503rollback si falla.
Umbralesrequired en ámbito habilitado; comportamiento opcional anterior conservado
para llamadaslegacy. PublicadorSKIPLOCKED20/país, ACKledger, backoff2..60s, lifecycle1s
con independencia de productorlegacy y señalpostcommitopcional. Sin nuevos endpoints
ni dependencias, noETL. Telemetríadeshabilitada/otro país quedanfuera de garantía.

Primer106 enfocadasPASS tras migracionesfresh/repeat/rollbackvacío hasta0017.
Primer118:112PASS/6FAIL por escalaDecimal en captura antes vs después de DB;
normalizadoNUMERIC6 con precisión50, conservando valores exactos e identidad.
Regresióncompleta877PASS/0skips24.33s; enfocadas118PASS. Adaptadas fixturesmock y
caso de savepointopcional para distinguirlo del modo transaccional obligatorio;
ningún test eliminado/desactivado. Faults/replay/regiones/conflicto/lifecycle cubiertos.

Reinicio real de API: primerproceso con almacenamientooutboxsimuladofallido deja
2pendientes/0capturas y2movimientos/saldo4. Nuevo proceso recupera2entregados/2capturas,
mismos2movimientos/saldo4. Chrome1test12.3s ySQL:20técnicos, cincoeventoscanónicos.
Upgradehistórico0015->0017 preserva movimiento5, nuevasmetadataNULL youtboxvacío.
GlobalcompletitudUNPROVEN para caducidad/rechazo; sin firmaClaire ni producción.

Finalenfocadas118PASS5.84s con start(None), revisiónoutboxPASS por criterios individuales. AST/JSON/fences/hashes/patrones y diffcheckPASS; ninguna prueba omitida ni secreto incluido.

Contenedor temporal de outbox cerrado tras comprobar label/sinvolúmenes; procesosAPI/Chrome cerrados por el arnés. Sin staging/commits/push/PR/deploy. Manifiesto final actualizado.

## Observaciones durables — continuación2026-12-17

Contexto/Rules/Git/README consultados. Planobservaciones antes de código.0018 amplía
CHECK5 y crea checkpoint. Intentos autorizados guardados antes422 sinstock/body/actor;
fallo503. Captura de caducidad en movimientos/lecturas/catálogo y scan100 con cursor,
primera bandera mensual/adopciónvalidada, SQLpaís/stockpositivo, sinbackfill.

Primer118 enfocadasPASS; nuevo134PASS8.26s. Primera completa897:892PASS/5FAIL por
suponer entrega en primerlote/flag en primerpágina en DB con pendientes antiguos.
Pruebas adaptadas a lotes/pasadas reales sin cambiar límites ni quitar tests. Añadido
hookfechacatálogo para riesgo transitorio previoalscan. Enfocada139 previa138PASS/1FAIL
por página con datosanteriores; se aísla producto de la página de fallo para comprobar
atomicidad del checkpoint. Completa final en nuevaDB898PASS35.74s y enfocadas139PASS16.52s.

Reinicio real5pendientes->5capturados, mismos2movimientos/saldo1. ScannerQA+1d en ambos
procesos hace entrar fecha31d enventana sinlecturas/edición; no cambiareloj del dominio.
PrimerChrome tuvo1testPASS y1error de callbackfuera deltest al cerrar conexión. Teardown
espera unrouteAll behaviorwait, no ignoreErrors; últimoChromePASS1test13.9s,20eventos/SQL.
Upgrade0015->0018PASS conserva movimiento5, metadataNULL, outbox/checkpointvacíos.

Revisiónvalidate-deliveryPASS porcriterios. AST/JSON/fences/hashes/defslegacy/patrones
PASS. NoPatientData, credencialesni cambios a context/Rules/MemoryBank/env/CI. SinETL,
commits/push/PR ni activacióncompartida. CompletitudglobalUNPROVEN, calendario/governanza
reales pendientes, no firmaClaire inventada.

Los dos contenedores nuevos de observaciones se cerraron tras comprobar etiqueta ysinvolúmenes; API/Chrome cerrados porQA. Manifiestoactualizado, sinstaging/commits/push/PR/deploy.

## Preparación de decisiones — 2026-12-17

Tras «continua», contexto/Rules/Git/briefing/diseño/spec consultados. No hora/calendario
corporativo niD09aprobados. Referencias públicas GOVUKEngland-Wales/OPMfederal leídas,
snapshot2027con12fechasUS(incluyeobservado2028en2027-12-31)/8UK. Simulación12mesesPASS:
enero4ambos, mayoUS3/UK4; propuesta deadlineearliest09UTC, triggerdía1 00:15UTC, reopen2meses.
Paquete/matrizdepermisos/policyJSON pendientes depropietario; realClaire/retención/acceso
internacional sinaprobación. Cierre/manifiesto/24REQ/18tasks no implementados.
Código/aplicaciones/briefing previos idénticos porhash; sin ETL, dependencia, migración,
infra/env/permisos ni testsfuncionales nuevos. JSON/fences/enlaces/fechas/hashchecksPASS.
RevisiónPASS documental, no éxitooperativo ni autorizaciónreal; sin staging/commit/push/PR.

## Ratificación del perfil — 2026-12-17

Propietario «autorizo» al paquete sintético: registrado calendario/plazo/reapertura y
matriz de diseño. Hash de secciones aprobadas verificado; ejemplos12 conservados.
Sin grants, schedules, ETL ni autoridad real de Claire. Preparado contrato de cierre
para BPP-T06 como diseño, no implementación. Código/apps/briefing previo sin cambios
por hash. JSON/enlaces/fences/24REQ/18tasks pendientes/diffcheckPASS; sin tests nuevos.
