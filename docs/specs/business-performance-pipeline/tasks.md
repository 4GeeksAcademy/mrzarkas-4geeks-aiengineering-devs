# Tasks — Business Performance Pipeline

## Ubicación vigente del ETL

Incremento autorizado posterior a PR9: la única implementación de extracción,
transformación, carga, subflows y worker está en
`data/pipelines/business_performance/src/healthcore_business_performance/`.
HTTP, permisos, DTO y modelos compartidos permanecen en la API central.
El adaptador HTTP delega en requests.monthly_pack/run_status/submit del paquete;
202 durable, tablas/KPI/contratos y mecanismos de recuperación se conservan.
Los estados de Git/ubicación anteriores son historia. Validación del incremento:
[etl-relocation-review](etl-relocation-review.md).

## Estado vigente de Parte3

**Parte3 implementada y validada en local para el perfil sintético ratificado:**
tres subflows reales con tasks existentes, recuperación/cancelación y pack mensual
Markdown desde publicaciones completas. Contratos/KPI/monedas deParte2 conservados.
Suite final1.028 PASS/0skips; enfocada22 PASS; diez casos nuevos como subconjunto del
full. [Revisión Parte3](part3-delivery-review.md) y [pack sintético](part3-board-pack-example.md).

Los estados anteriores deParte3 preparada/pendiente son historia. Push/PR conjunta
conParte2 al final, sin fusión ni despliegue automáticos. Gobernanza/aceptación
docente/producción separadas. Sin dashboard/UI o dependencias nuevas.

## Estado vigente — cierre técnico local

**Parte2 cerrada técnicamente para el perfil sintético ratificado; Parte3 preparada,
no implementada.** Suite final1.018 PASS/0skips, matriz de12criterios y12escenarios
con equivalencias explícitas. T16 validado localmente; T17 revisado y commits locales
autorizados; push/PR pendientes. Aceptación docente y operación real separadas.

[Revisión final](part2-delivery-review.md) · [Matriz](part2-acceptance-matrix.md) ·
[Candidato Git](part2-git-preparation.md) · [Parte3](part3-preparation.md).

## Historia de la reconciliación e incrementos

Los estados/contadores fechados que siguen describen incrementos anteriores;
la referencia vigente es el cierre técnico de arriba. Se conservan los requisitos
y criterios originales y las revisiones/evidencias históricas.

Reconciliación documental: 2026-12-28. Rama `feature/business-performance-pipeline-design`, HEAD `b5d0fd3`, con `main` `576801f` integrado. **Parte 1 documentada; Parte 2 implementada parcialmente en el working tree y sin commit; Parte 3 pendiente.** Esta revisión modifica sólo documentación, no introduce funcionalidades ni concede aprobación de piloto o producción.

[Spec](spec.md) · [plan](plan.md) · [diseño](../../../data/pipelines/PIPELINE_DESIGN.md) · [estado](implementation-readiness.md).

Los18 IDs, dependencias, requisitos y criterios originales se conservan. La columna de estado inicialPENDING se reemplaza por el estado observado: `IMPLEMENTED_COMMITTED` sólo para productores integrados; `IMPLEMENTED_LOCAL` para incremento local; `PARTIAL` cuando el criterio completo sigue abierto. Ninguna etiqueta equivale a aceptación académica, cierre de Parte 2 o permiso de uso real. Las dependencias de gobernanza real no se presentan ratificadas.

| ID | Descripción atómica | Dependencias | Requisitos EARS | Evidencia esperada | Criterio de aceptación | Estado observado | Evidencia / pendiente actuales |
|---|---|---|---|---|---|---|---|
| BPP-T01 | Ratificar semántica de fuentes y coste | G0: propietario y fuente | BPP-REQ-001, BPP-REQ-004, BPP-REQ-005, BPP-REQ-008, BPP-REQ-009, BPP-REQ-019 | Decisión D01 y contrato versionado | Cuatro eventos exactos, coste exacto y semántica ratificada | PARTIAL | Fuentes/coste ratificados para prototipo; decisiones reales pendientes. Ver synthetic-policy-authorization.md. |
| BPP-T02 | Ratificar departamento, lotes, episodios y calendario | T01 | BPP-REQ-002, BPP-REQ-003, BPP-REQ-009, BPP-REQ-011, BPP-REQ-019 | Decisiones D02/D03/D09 y calendarios aprobados | Una fila clínica-mes; lotes distintos y plazo definido | PARTIAL | Departamento/lotes/episodios y calendario sintéticos ratificados; sólo 2027, sin calendario corporativo. |
| BPP-T03 | Obtener revisión de gobernanza y permisos | T01, T02; G1 | BPP-REQ-020, BPP-REQ-021, BPP-REQ-024 | Revisión de Claire, permisos y entorno aislado | Sin PHI; mínimo privilegio y revisión válida | PARTIAL | Matriz local aplicada; revisión real de Claire y credenciales operativas pendientes. |
| BPP-T04 | Implementar contratos y productores de entrada y consumo | T01–T03; autorización de contratos | BPP-REQ-004, BPP-REQ-005, BPP-REQ-008, BPP-REQ-019, BPP-REQ-021 | Eventos sintéticos con coste, clínica, departamento y operación | eventId estable en reintentos; AC02/03/04 pasan | IMPLEMENTED_COMMITTED | supply_producer/supply_schemas/0016–0018 en main; tests de suministros y 898 PASS de telemetría. |
| BPP-T05 | Implementar eventos canónicos de stockout y caducidad | T01–T03; fuente de caducidad aprobada | BPP-REQ-004, BPP-REQ-008, BPP-REQ-009, BPP-REQ-019, BPP-REQ-021 | Eventos de cruces de umbral y banderas de lote | Un hecho por episodio y lote-mes; sin duplicados semánticos | IMPLEMENTED_COMMITTED | Umbrales, outbox y scanner de caducidad en main; observaciones/episodios/lote-mes verificados. |
| BPP-T06 | Implementar manifiesto de cierre y actividad | T04, T05 | BPP-REQ-003, BPP-REQ-007, BPP-REQ-013, BPP-REQ-019 | Manifiesto de cobertura y reconciliación de volúmenes | Actividad sin eventos produce Incomplete; cero exige cobertura | IMPLEMENTED_LOCAL | source_closure.py/0019; source-closure-delivery-review.md. Control sintético explícito; emisor real pendiente. |
| BPP-T07 | Preparar packaging, Prefect, deployments y Blocks | T03; aprobación de dependencias e infraestructura | BPP-REQ-016, BPP-REQ-020, BPP-REQ-023, BPP-REQ-024 | Imports reproducibles y configuración sin secretos | API central conservada; ninguna credencial en repositorio | PARTIAL | Prefect 3.9.5/CLI/packaging locales; deployments/Blocks compartidos pendientes. |
| BPP-T08 | Crear nuevas migraciones de reporting autorizadas | T02, T03; autorización de almacenamiento | BPP-REQ-002, BPP-REQ-010, BPP-REQ-013, BPP-REQ-014, BPP-REQ-015 | DDL exacto y pruebas PostgreSQL aisladas | UNIQUE clínica-mes, registros de corrida y fencing válidos | IMPLEMENTED_LOCAL | Nueva0024: diez columnas normativas, linaje separado y tabla original conservada. Copia poblada, replay y bloqueo de publisher activo verificados. |
| BPP-T09 | Implementar extractor y comparación de snapshots | T04–T08 | BPP-REQ-004, BPP-REQ-006, BPP-REQ-007, BPP-REQ-012, BPP-REQ-014, BPP-REQ-019 | SnapshotRef durable y AC06/07/09 | Scan completo detecta cambios; sin CDC supuesto | IMPLEMENTED_LOCAL | extraction.py/0020; snapshots y diferencias. La recuperación de grupos corresponde aT13. |
| BPP-T10 | Implementar transformación pura y fixtures golden | T09 | BPP-REQ-001, BPP-REQ-002, BPP-REQ-005, BPP-REQ-008, BPP-REQ-009, BPP-REQ-019 | OutputRef con hash y AC02/03/04 | Decimal y resultados deterministas; departamentos reconciliados | IMPLEMENTED_LOCAL | metrics.py/transformation.py/0021; golden y suite 983 previa. XML transformation-tests antiguo contiene1 fallo. |
| BPP-T11 | Implementar staging y publicación idempotente | T08, T10 | BPP-REQ-010, BPP-REQ-013, BPP-REQ-014, BPP-REQ-019 | AC05/09 y pruebas de transacciones con fallos | Retry 1.412/847 correcto; run y watermark atómicos | IMPLEMENTED_LOCAL | AC05 validado con equivalencia E1 explícita:1412 claves de entrada,847 parciales, rollback/ACK/retry/hash limpio; salida clínica-mes exacta y0024 normalizado. |
| BPP-T12 | Implementar leases, fencing y dedup de solicitudes | T08, T11 | BPP-REQ-015, BPP-REQ-017 | AC08: carreras, expiración y solicitud repetida | Un propietario; token obsoleto rechazado; replay idempotente | IMPLEMENTED_LOCAL | publication/jobs/0022–0023; lease, fencing, replay y manual-vs-scheduler verificados. |
| BPP-T13 | Implementar correcciones y backfill | T09, T11, T12 | BPP-REQ-006, BPP-REQ-011, BPP-REQ-012, BPP-REQ-014, BPP-REQ-015 | AC06: cambio de mes, coste y periodo cerrado | Recalcular grupos anterior y nuevo; backfill explícito | IMPLEMENTED_LOCAL | Política sintética ratificada: cadena por hash, correcciones de coste/mes/clínica y recálculo de ambos grupos con origen intacto. Sin anulación/devoluciones ni cambios de país/moneda. |
| BPP-T14 | Implementar flow, tres tasks y checkpoints | T07, T09–T13 | BPP-REQ-003, BPP-REQ-013, BPP-REQ-014, BPP-REQ-016, BPP-REQ-023 | AC07/09: estados, reinicio y timeout | Completed sólo después de commit; contratos estables | IMPLEMENTED_LOCAL | Tres tasks/retry/checkpoints, renovación CAS y cancelación; 0025 añade heartbeat durable y correlación Prefect. Diagnóstico basado en checkpoints y marker. Aceptación global T16 pendiente; calendario sintético 2027. |
| BPP-T15 | Implementar tres rutas y polling en la API central | T03, T07, T12, T14 | BPP-REQ-017, BPP-REQ-018, BPP-REQ-020 | OpenAPI y pruebas 202/401/403/409/422/503 | Body del briefing; dispatcher durable; sin ETL en router | IMPLEMENTED_LOCAL | Cuatro rutas en router.py;202/roles/scopes/replay; reporting-api-delivery-review.md. Contratos completos/tipos a armonizar. |
| BPP-T16 | Validar E2E aislado y los doce escenarios | T04–T15 | BPP-REQ-001, BPP-REQ-003, BPP-REQ-007, BPP-REQ-010, BPP-REQ-011, BPP-REQ-012, BPP-REQ-014, BPP-REQ-015, BPP-REQ-016, BPP-REQ-017, BPP-REQ-019, BPP-REQ-020, BPP-REQ-021 | AC01–12 con fixtures de suministros y logs sanitizados | Cero fallos obligatorios; sin publicación parcial ni FX | VALIDATED_LOCAL | Matriz AC01–12/escenarios1–12 comprobada contra XML final1.018 PASS/0skips. Perfil sintético y equivalencias E1–E3 explícitos; aceptación docente separada. |
| BPP-T17 | Revisar entrega, regresión, permisos y diff | T16 | BPP-REQ-020, BPP-REQ-021, BPP-REQ-022, BPP-REQ-024 | validate-delivery y guard de regresión | PASS del alcance aprobado; archivos protegidos intactos | COMMITTED_LOCAL_PUSH_PENDING | Código en cuatro commits locales y entrega en el commit documental que contiene este estado. Revisión técnica PASS; push/PR pendientes. |
| BPP-T18 | Evolucionar a subflows y pack/dashboard | Parte 2 PASS; nuevo alcance aprobado | BPP-REQ-001, BPP-REQ-013, BPP-REQ-018, BPP-REQ-023 | Pruebas de contratos antes y después de dividir flows | Mismos KPI y contratos; sin FX ni cambio semántico | IMPLEMENTED_LOCAL | Tres subflows y pack Markdown implementados;1.028 PASS/0skips y contratos congelados preservados. Sin UI nueva; Git/aceptación docente separados. |

## Evidencia y secuencia pendiente

`../telemetry-remediation/business-final-tests.xml` registra 983 tests/0 fallos/0 errores/0 skips del 18 de diciembre; no es una nueva ejecución ni prueba de código comprometido. Cinco XML de este expediente contienen fallos históricos, incluido transformation-tests.xml: se identifican en implementation-readiness.md y no cuentan comoPASS vigente.

Continuar con T14/T16: completar observabilidad y mapear la aceptación exacta. Retry y correcciones de grupos están implementados localmente para el perfil sintético ratificado. DespuésT17 sobre el candidato aislado. La revisión real limita la operación clínica; no exige convertir una entrega académica sintética en producción. No rehacerT04/T05 ni modificar el reporte técnico integrado.

## Historia del incremento de retry/backfill (anterior a 0024)

Nueva suite990PASS/0skips y siete casos en retry-backfill-tests.xml (subconjunto del full). Revisión: [retry-backfill-delivery-review.md](retry-backfill-delivery-review.md). T11verifica1.412/847keys de entrada sin cambiar grain. T13incorpora replaymultimesinterno y guard de instancia; correcciones completas de fuentes siguen pendientes. T08quedaPARTIALpor cuatro columnas adicionales en0022.

## Estado posterior al incremento de renovación

T08/T13 ya están implementados localmente para el alcance ratificado; las menciones
anteriores de desviación/correcciones pendientes son historia del incremento 990.
T14 añade renovación cada 30 segundos, timeout de renovación, cancelación del
trabajo cooperativo y recuperación por marker/checkpoint. Conserva el límite de
tres intentos y el calendario 2027. La correlación con Prefect y la observabilidad
completa siguen abiertas. T16/T17/T18 no se declaran completos.

## Evidencia final de renovación y cancelación

La suite completa final registra **1.009 pruebas, cero fallos, errores u omisiones**
en PostgreSQL sintético tmpfs nuevo. Los nueve casos de liveness-tests.xml son un
subconjunto de esa ejecución, no otra suite. La primera completa tuvo un fallo en
la sincronización de una prueba nueva; se conserva como histórico. Tras esperar
explícitamente el arranque del executor antes de inyectar el fallo, la suite pasó.
Ver [liveness-delivery-review.md](liveness-delivery-review.md) y liveness-checks.json.
T14 sigue parcial: correlación Prefect y observabilidad completa pendientes.
Sin commit/push ni modificaciones del entorno compartido.

## Estado vigente tras T14

T14 implementado localmente para el perfil sintético ratificado: tres tareas,
recuperación, renovación/heartbeat durable y correlación con Prefect. Diagnóstico
interno por entorno/país, con checkpoints verificados, conteos, versiones/hashes
y marker; metadata Completed sin publicación no confirma éxito. Las menciones
anteriores de correlación pendiente son historia del incremento de liveness.

Suite final: **1.014 pruebas, cero fallos/errores/skips**. Cinco casos nuevos en
observability-tests.xml son un subconjunto del full, no otra ejecución. La enfocada
inicial21 PASS precede los campos finales de heartbeat/versiones. Evidencia y
límites: [observability-delivery-review.md](observability-delivery-review.md).
T16 matriz de aceptación global, T17 revisión final/Git y T18 Parte 3 siguen
pendientes. Calendario 2027 conservado; sin migración compartida, commit o push.

## Cierre Git autorizado

«Haz los commits» autoriza la partición revisada. Código en cuatro commits y
documentación en el quinto que contiene esta actualización. Los estados anteriores
de candidato/preparación se conservan como historia; no se ejecutó push ni PR.

## Entrega conjunta preparada

La Parte3 tiene dos commits de código y el commit documental que contiene esta
revisión. El usuario pidió una sola PR Parte2/Parte3 al final. La validación
completa1028, contratos congelados y ambos hitos se incluyen en la revisión;
no se autoriza fusión ni despliegue automático.
