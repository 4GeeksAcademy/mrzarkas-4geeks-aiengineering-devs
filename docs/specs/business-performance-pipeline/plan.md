# Plan — Business Performance Pipeline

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
con equivalencias explícitas. T16 validado localmente; T17 revisado y candidato Git
preparado, sin commit/push/PR. Aceptación docente y operación real separadas.

[Revisión final](part2-delivery-review.md) · [Matriz](part2-acceptance-matrix.md) ·
[Candidato Git](part2-git-preparation.md) · [Parte3](part3-preparation.md).

## Historia de la reconciliación e incrementos

Los estados/contadores fechados que siguen describen incrementos anteriores;
la referencia vigente es el cierre técnico de arriba. Se conservan los requisitos
y criterios originales y las revisiones/evidencias históricas.

Reconciliación documental: 2026-12-28. Rama `feature/business-performance-pipeline-design`, HEAD `b5d0fd3`, con `main` `576801f` integrado. **Parte 1 documentada; Parte 2 implementada parcialmente en el working tree y sin commit; Parte 3 pendiente.** Esta revisión modifica sólo documentación, no introduce funcionalidades ni concede aprobación de piloto o producción.

[Spec](spec.md) · [tasks](tasks.md) · [diseño](../../../data/pipelines/PIPELINE_DESIGN.md) · [estado actual](implementation-readiness.md).

## Parte 1: diseño y reconciliación

La baseline original 6919c36 y el diseño 1e419e4 se conservan en Git y en delivery-review.md como historia. La entrega de telemetría se integró en main mediante PR4–8; el merge b5d0fd3 incorpora main 576801f en esta rama. El reporte técnico y las fuentes canónicas ya existen y no se modifican aquí. El briefing original permanece intacto y sin seguimiento.

Esta reconciliación actualiza diseño/spec/plan/tasks/estado y marca la revisión original como histórica. Conserva16 secciones,24 REQ,18 tareas, cuatro KPI y sus criterios. Criterios de salida: enlaces reales, tablas/fences/IDs correctos; descripción del estado basada en código; evidencias fechadas; ningún cambio fuera de documentación. Validación y limitaciones en reconciliation-review.md.

## Parte 2: incrementos ya presentes

| Gate | Estado observado | Pendiente |
|---|---|---|
| G0 negocio/semántica | Perfil sintético ratificado; cuatro fuentes y fórmula definidos | Calendario corporativo/referencias fuera de 2027 |
| G1 privacidad/permisos | Roles/scopes locales y entorno sintético; autorización de incrementos registrada | Gobernanza real y credenciales operativas separadas |
| G2 fuentes | Productores canónicos, ledger/outbox/scanner integrados en Git | Emisor operativo de cobertura real; no reconstruir históricosNULL |
| G3 datos/orquestación |0019–0023, snapshot, métricas, publicación, leases y Prefect locales | Correcciones entre grupos, backfill multimes, retry1.412/847 y observabilidad completa |
| G4 aplicación | Tres rutas más polling,202 durable y worker recuperable locales | Homogeneizar contrato completo/tipos y evidencias vigentes |
| G5 entrega | Revisiones parciales;983 PASS histórico | Matriz AC01–12, diff/candidato definitivo, validación y cierre Git |

## Secuencia para continuar

1. Usar tasks.md como matriz vigente; no tratar todos los incrementos comoPENDING ni todos comoDONE.
2. CubrirT11/T13/T14/T16 sin alterar los cuatro KPI, grain, precisión, monedas, origenRO o reporte técnico.
3. Revisar calendario operativo soportado: scheduler sólo 2027; no 2026/2028. Mantener relojes sintéticos de QA explícitos.
4. Actualizar evidencia enfocada: los XML fallidos se conservan como históricos, no se presentan comoPASS.
5. Preparar un candidato aislado con implementación, migraciones/dependencias coherentes y docs; revisarT17 y validate-delivery antes de cualquier commit/publicación nueva. No incluir briefing ni archivos protegidos automáticamente.

## Parte 3

T18 subflows/pack/dashboard permanecePENDING. Reutilizar contratos verificados de snapshots/salidas; no FX ni indicadores de pacientes. Separar el cierre académico de aprobación clínica/producción.

## Límite de esta tarea

Sólo reconciliación documental. No se ejecuta ETL ni se cambia código, políticasJSON, dependencias, migraciones, auth, CI/infra, Rules o Memory Bank. No se crea commit/push por esta reconciliación. Las aprobaciones anteriores de valores sintéticos no se vuelven a solicitar; no equivalen a revisión real de Claire.

## Continuación: retry y backfill interno

Implementado backfill.py con UUID estables, controles manuales por mes y markers; sin cambiar contratosHTTP ni fuentes. Prueba1412/847 sobre staging de entradas, no sobre1412clínicas ficticias. La tabla local0022 añade cuatro columnas de linaje;T08 siguePARCIAL por esa desviación física. Resultados del incremento en retry-backfill-delivery-review.md.

## Incremento concluido localmente: T08 y políticaT13

Nueva0024 y proyección de revisiones ratificadas validadas:24tests enfocados/1.000fullsin skips. Se conserva el esquema anterior, se separa linaje y se mantienen contratos/fuentes. T08/T13implementados para el perfil sintético autorizado; T14observabilidad/calendario, matrizT16, revisiónGitT17 yParte3siguen pendientes. Sin commit/push/deploy ni migración compartida.

## Continuación T14 — alcance de renovación

Criterios y límites en [liveness-plan.md](liveness-plan.md). Renovar la reserva
vigente, cancelar trabajo cooperativo al perderla y recuperar checkpoints/markers
sin duplicación ni Pending sin intentos. Mantener calendario ratificado 2027.
T14 continúa parcial hasta cerrar correlación/observabilidad; T16 confirma la
aceptación global. Sin nuevos contratos, migraciones, dependencias o Git.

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
