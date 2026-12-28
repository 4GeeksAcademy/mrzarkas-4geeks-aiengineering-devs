# Candidato Git — Parte2

Referencia local: feature/business-performance-pipeline-design, HEADb5d0fd3.
El [manifest](part2-candidate-manifest.json) identifica los archivos y hashes;
el diff candidato está en la ruta temporal indicada allí. No se ha hecho stage,
commit, push ni PR. El manifest se actualiza tras la revisión documental final.

## Partición propuesta de commits

1. **Modelo y cierre de fuentes:** SourceClosureManifest/source_closure,
   modelos reporting, registro del modelo, source_revision_models y migraciones
   nuevas0019–0025. Conserva las migraciones y clases existentes.
2. **ETL, métricas y publicación:** extracción/transformación/cálculo/linaje,
   publicación, backfill/revisiones y pruebas/golden/helpers correspondientes.
3. **API y worker:** rutas/DTO/policies/privacy/service/jobs/liveness/clock,
   wiring main y pruebas HTTP/auth/worker/aceptación. Incluye el helper QA de
   PostgreSQL aislado que prepara la base de orquestación. El polling usa enum
   existente; ninguna autenticación o política original se sustituye.
4. **Prefect y operación:** orchestration/observability/calendar/scheduler/
   local_runner, dependencia/lock/export existentes y pruebas Prefect/diagnóstico.
5. **Entrega:** README bilingües, diseño/SDD/evidencia y preparación de Parte3.

La partición es propuesta, no commits creados ni pruebas de cada prefijo. Antes de
crear cada commit se revisan dependencias/imports y validaciones apropiadas. La
suite1018 valida el candidato completo. No se hace squash automático.

## Exclusiones y aprobación

No incluir briefing original, Memory Bank, Rules, secretos/env, infraestructura,
CI ni aplicaciones. No cambiar ni borrar archivos originales para acomodar el
historial. Los XML históricos quedan identificados como históricos y no sustituyen
la evidencia final. Los archivos nuevos de esta revisión forman parte del candidato.

AGENTS.md exige aprobación expresa para commits/push/PR. El encargo de cerrar la
Parte2 autoriza la revisión técnica y la preparación; las operaciones Git no se
ejecutan por inferencia. El siguiente permiso se refiere al candidato concreto,
no a una modificación abierta de código o despliegue. Fusión con main requiere
su propia instrucción si no se solicita junto con la publicación de la rama.

## Actualización de autorización y cierre Git local

El desarrollador autorizó expresamente «haz los commits». El código está
registrado en cuatro commits locales:

- 46931ae02e — feat(reporting): add source closure and reporting storage
- 4916456e68 — feat(reporting): implement metrics publication and backfill
- 97285d9bc7 — feat(reporting): expose monthly API and durable worker
- 52d930141f — feat(reporting): add local Prefect orchestration and diagnostics

El quinto commit incorpora la documentación/evidencia y esta actualización. Los
párrafos anteriores de preparación son el registro previo a dicha autorización.
Se verificaron imports/OpenAPI y pruebas rápidas de cada prefijo; el calendario
JSON se incluyó con Prefect para que su prueba no dependiera del commit documental.
No se cambió el código validado con1.018pruebas. No se ejecutó push ni PR.

### Validación de los commits intermedios

Primer prefijo:1prueba de contratos/imports/OpenAPI. Prefijos2–4:24pruebas rápidas
aprobadas cada uno; Prefect además5pruebas de calendario/guard local aprobadas.
Una prueba intermedia detectó que el calendario JSON se había reservado para
documentación; se incluyó con el cuarto commit y pasó. No se modificó su contenido.

Git detectó whitespace al final de líneas dentro de trazas JUnit históricas. Se
preservaron sus bytes: revisión normal para código/Markdown y revisión Git de XML
con blank-at-eol excluido sólo en esos artefactos, más parse/hash de34XML. No se
cambió configuración Git persistente, Rules ni evidencia original. La validación
del commit documental es de formato/hashes/enlaces; no una nueva ejecución1018.
