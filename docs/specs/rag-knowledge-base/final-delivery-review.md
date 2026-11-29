# Hito 7 — validate-delivery final

Fecha: **2026-11-29**, Europe/Madrid.

## Task

Registrar la aceptación humana final solicitada por el usuario, la decisión
«El modo oscuro no aplica» y el cierre del ejercicio RAG educativo.
Este informe sucede a [delivery-review.md](delivery-review.md), cuyo bloqueo
se limitaba a la aceptación humana final. Skill `validate-delivery` leída
explícitamente; revisión sin modificar implementación ni ejecutar servicios.
La escritura de este registro está autorizada por la petición del usuario.

## Change reference

`main` @ `ca3ecab88f6800d59442acd4f2eb9141d480df37`, merge publicado con
los ocho commits funcionales. El árbol del merge coincide con la rama RAG
revisada (`ab6578cd466b94593d456bb1bd26a74f6a0d37bc`).
El registro de cierre posterior es un cambio de documentación y metadata;
no está incluido en ese merge. El usuario autorizó posteriormente «haz commit
y push» para publicarlo en un commit documental separado sobre `main`.
El hash y la sincronización de esa publicación se verifican mediante Git.

## Files inspected

- Contexto: CONTEXT.md, AGENTS.md, Memory Bank obligatorio, índice y conventions.
- Rules: índice, 01-project-conventions, 07-git-workflow, 09-sensitive-data,
  04-data-conventions y 08-documentation; skill validate-delivery.
- README raíz/docs, diseño RAG, spec/plan/tasks, implementation-status,
  delivery-review, human-answer-review y human-final-acceptance.
- Evidencia: requirements-review.json, f09-delivery-status.json y
  commit-validation.json; revisión previa de implementación y diff íntegro
  de este cambio documental, incluidos los archivos nuevos.

## Acceptance matrix

| Criterio | Estado | Método y evidencia |
|---|---|---|
| AC-01 | PASS | Fuentes obligatorias consultadas en orden; contexto/Rules disponibles. |
| AC-02 | PASS | Cierre educativo de cuatro políticas; conserva abstenciones y límites, sin aprobación sanitaria atribuida. |
| AC-03 | PASS | Sólo docs/specs, docs/rag y data/eval; arquitectura de aplicación sin cambios. |
| AC-04 | PASS | Rules consultadas; historial Git preservado, metadata en eval, sin modificar Rules/Memory. |
| AC-05 | PASS | Usuario autoriza registrar su aceptación y no aplicabilidad del tema; sin cambios a configuración, corpus ni archivos protegidos. |
| AC-06 | PASS | Diff documental revisado: sin claves, PHI o pacientes; originales y fuentes protegidas sin cambios. |
| AC-07 | PASS | Evidencia vigente de pruebas para el mismo código; comprobación documental de diff, enlaces, JSON, hashes y alcance. |
| AC-08 | PASS | Aceptación explícita en human-final-acceptance; actualizados G09, tareas F09 y estados JSON. Tema no aplicable por decisión del usuario. |
| AC-09 | PASS | Cambios limitados a registros de cierre autorizados; commit y push documental autorizados posteriormente, sin despliegue. |
| AC-10 | PASS | Cita exacta de la decisión, referencia aceptada, artefactos, comandos y estados históricos conservados. |

| Criterio del hito | Estado | Evidencia y disposición |
|---|---|---|
| AC-RAG-01 | PASS | Corpus 4/4, hashes y 14 chunks; revisión técnica previa y pruebas corpus/chunking. |
| AC-RAG-02 | PASS | Cinco funciones, embeddings/generación separados, modelos originales; dimensión medida 1024. |
| AC-RAG-03 | PASS educativo local | Indexación idempotente, IDs y ownership; index-validation y revisión previa. |
| AC-RAG-04 | PASS | Recuperación con cutoff medido 0.42578167, generación fundamentada y abstención. |
| AC-RAG-05 | PASS | Contrato POST, permisos admin/technology/patientAccess y privacidad; pruebas API/contratos previas. |
| AC-RAG-06 | PASS | UI y accesibilidad evaluadas. Modo oscuro NO APLICA por aceptación explícita del responsable; no se declara implementado. |
| AC-RAG-07 | PASS con observaciones | Recall@3 8/8, revisión humana de 13 casos, lagunas N01/N04 conservadas. |
| AC-RAG-08 | PASS | Diseño/README y evidencia medidos; registro de cierre enlazado desde diseño y SDD. |
| AC-RAG-09 | PASS | Revisión técnica válida y aceptación humana final registrada para el ejercicio. |
| AC-RAG-10 | PASS | Gates históricos conservados; se cierra después de aceptación explícita, sin inventar aprobación de Cumplimiento. |

RAG-T09-01: revisión integral satisfactoria. RAG-T09-02: ocho commits revisables,
push y merge directo autorizados; no se creó PR para el RAG y no se atribuye uno.
La vía de entrega elegida expresamente por el usuario fue merge a main.
RAG-T09-03: aceptación humana del responsable del proyecto registrada, sin
atribuirle un cargo empresarial ni una firma independiente inexistente.

## Validation commands

| Comando y evidencia | Estado y resultado |
|---|---|
| `git status --short --branch` antes de registrar | PASS, exit0; main sincronizado y sin cambios locales preexistentes. |
| `git diff --check` después del registro | PASS, exit0. |
| `python3 /private/tmp/hc-rag-check-final-acceptance.py` | PASS, exit0; JSON/enlaces nuevos, estados, alcance y corpus/protegidos. |
| `services/central-api/.venv/bin/python -m pytest data/pipelines/knowledge/tests -q` durante revisión del merge | PASS, exit0; 64 passed in 2.28s. No repetido al registrar documentos. |
| Regresión API aislada y UI/types de la revisión de commits | PASS según [commit-validation.json](../../../data/eval/rag-knowledge-base/commit-validation.json): 751 base + 8 dedicadas = 759 distintas; UI 73. No se presentan como ejecuciones nuevas. |
| Evaluación y UI→API→modelos reales educativas | PASS según answer-quality-report, retrieval-report y default-compose-start; no llamadas nuevas. |

**NOT RUN para este cambio documental:** suites de aplicación repetidas,
llamadas LLM, indexación, builds o despliegues. El código, configuración, fuentes,
gold, modelos, umbral y límites permanecen iguales al merge validado.
Los controles documentales no se cuentan como nuevas pruebas de aplicación.

## Risks

Las lagunas de Documento A y exactamente 24h permanecen en las fuentes y son
aceptadas como abstenciones correctas. Proveedor, alcance de las métricas y
limitaciones locales siguen documentados en el diseño; cierre del ejercicio
no equivale a preparación de producción. La aceptación corresponde al usuario
responsable del proyecto, no a una revisión sanitaria externa ni a una nota
oficial del curso. Los logs temporales pueden caducar; las evidencias resumidas
y hashes quedan en el repositorio. La publicación del registro documental se
comprueba por su commit y la sincronización de `main` con `origin/main`.

## Corrective recommendations

Ninguna corrección pendiente para cerrar el alcance educativo aceptado.
Las futuras ampliaciones, fuentes revisadas o uso real requieren su propia
autorización y validación.

## Final status

**PASS. Hito 7 RAG educativo terminado, F09/G09 cerrado.** Aceptación humana
registrada y modo oscuro no aplicable por decisión expresa del usuario.
No declara terminado todo el roadmap de HealthCore ni autoriza producción.
