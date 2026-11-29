# Hito 7 — Revisión técnica final de entrega

## Cierre vigente del ejercicio — 2026-11-29

**Hito 7 educativo terminado; F09/G09 PASS.** El usuario registra la aceptación
humana final y declara que el modo oscuro **no aplica**. Evidencia:
[aceptación humana final](human-final-acceptance.md) y
[validate-delivery final](final-delivery-review.md).
Implementación integrada y publicada en `main` mediante merge `ca3ecab`, con
ocho commits funcionales conservados. No se creó PR para el RAG; se utilizó el
merge directo expresamente solicitado. No implica autorización de producción.

Este cierre prevalece sobre todos los estados anteriores de este documento,
incluidos los encabezados históricos que dicen «vigente», «pendiente» o
«BLOCKED». Se conservan para trazabilidad; no describen el estado final actual.


Fecha: 2026-11-29,Europe/Madrid. Este informe prevalece sobre revisiones históricas
para el estado técnico actual. No sustituye el sign-off humano final.

## Task

Implementar por fases el SDD RAG educativo autorizado: pipeline reutilizable,
Qdrant aislado,API y backoffice,pruebas/evaluación y documentación final. Se
incorpora la corrección de telemetría autorizada expresamente y la revisión de
respuestas aportada por el usuario. No se amplía a PHI,piloto/producción ni Git
remoto. Skill validate-delivery leída explícitamente; sin invocación automática
supuesta. Informe guardado por petición expresa de documentar evidencia/pendientes.

## Change reference

Rama `feature/rag-knowledge-base`,HEAD `09cc3ac3ef827b11c3e7d2255bae4a17a43c1af8`.
Sin staging,commits,push,PR,merge o despliegue. Cambios anteriores conservados.

## Files inspected

CONTEXT,AGENTS,Memory obligatorio/índice/conventions; nueve Rules según ámbito;
README raíz/docs/pipelines/API/backoffice,arquitectura vigente y SDD completos.
Corpus4,paquete knowledge/pruebas,contratos/API/auth/privacy,UI/proxy/types,
Compose/Docker/locks/dependencias/env local privada y derivados/evaluación.
Revisión previa del código contrastada con hashes de inicio de esta sesión:
no código de aplicación o tests cambiado hoy,sólo documentación/configuración
no secreta y metadata de revisión. Nuevos README y diseño leídos y ejemplos
parseados. Diff tracked y contenido no rastreado considerados por separado.

Inventario exhaustivo:[change-audit.json](../../../data/eval/rag-knowledge-base/change-audit.json).
Evidencia por cada uno de los60requisitos:
[requirements-review.json](../../../data/eval/rag-knowledge-base/requirements-review.json).
Versiones/firmas/contratos previos:
[compatibility-review.json](../../../data/eval/rag-knowledge-base/compatibility-review.json).

## Acceptance matrix

| Criterio | Estado | Método y evidencia observada |
|---|---|---|
| AC-01 Contexto | PASS | Lecturas en orden y hash CONTEXT constante; contexto real contrastado con documentación histórica. |
| AC-02 Negocio | PASS | Corpus sólo políticas educativas,paises/excepciones conservados,fuentes sin cambios; Documento A y24h son lagunas conocidas,sin políticas inventadas. |
| AC-03 Arquitectura | PASS | Un paquete data/pipelines,API central y backoffice existente; web pública separada,ningún segundo servicio. |
| AC-04 Rules | PASS | uv/pnpm,bilingüe,datos derivados separados,lecturas/gates,secrets y revisión; Rules/Memory intactos. |
| AC-05 Autorización | PASS | Usuario aprobó dependencias/env/infra/storage/API/permisos/UI y luego corrección2líneas del test. Archivos prohibidos,originales/migraciones conservados. |
| AC-06 Secretos/PHI | PASS |60protegidos comprobados,0 cambios; valores reales de claves no aparecen en archivos de entrega,cuatro variables originales iguales,env original como prefijo exacto. Filtro restrictivo,no detector universal PHI. |
| AC-07 Pruebas | PASS |64offline actuales,759API distintos en entornos adecuados,73UI,types/builds,Chrome/Axe,evaluación y ASGI reales previos; código no cambió hoy. Historial de fallos documentado. |
| AC-08 Aceptación total | BLOCKED | Capacidades y F00–F08 verificadas; cierre del hito aún requiere sign-off humano final según AC-RAG-09/tasksF09. |
| AC-09 Diff | PASS | Alcance explícito,fuentes intactas,versiones previas/permisos preservados,nuevos archivos revisados;sin staged. |
| AC-10 Evidencia | PASS | Artefactos y métodos para60REQ,comandos/results y límites; no aprobación Claire ni máximos/SLA inventados. |
| AC-RAG-01 | PASS | Corpus4pins byte-identical,14bundles3/4/4/3,cobertura cuerpo;corpus/chunking tests. |
| AC-RAG-02 | PASS |5funciones sync,modelos separados exactos,embedding1024/Cosine,fingerprint comprobado. |
| AC-RAG-03 | PASS técnico local |Index real14puntos/IDs estables/repeat0calls,locks/publicación/ownership/failpoints en mocks/copias;sourcechanges requieren admisión/pin autorizado,sin editar originales reales. |
| AC-RAG-04 | PASS |Retrieve0..k/cutoff,generación fundamentada o abstención,query1+1;pruebas y13casos educativos. |
| AC-RAG-05 | PASS |POSTcontrato mínimo,roles/área,errores privados,bounds/capacidad/health;contratos/capabilities anteriores preservados salvoknowledge. |
| AC-RAG-06 | PASS |UI existente,loading/error,duplicados,texto inerte,memory/abort/reload,WCAG cuatroanchos;no darkmode nuevo por condición WHERE. |
| AC-RAG-07 | PASS con observaciones |Gold8frozen,Recall8/8=1.00,split separado8+4,revisión humana recibida y dos lagunas de fuente conservadas;no faithfulness universal. |
| AC-RAG-08 | PASS |[rag-design.md](../../rag/rag-design.md),README bilingües,parámetros medidos,comandos/TLS/rollback/GC/limits;enlaces y ejemplos verificados. |
| AC-RAG-09 | BLOCKED para cierre |Revisión técnica ejecutada;sign-off humano del hito no aportado. Acciones Git/deploy siguen expresamente excluidas. |
| AC-RAG-10 | PASS |Gates respetados: bloqueos anteriores resueltos con autorización/revisión,y G09 no declarado completo sin aprobación humana. |

Las observaciones N01/N04 no son aprobaciones de nuevas reglas. El usuario
consideró correctas las respuestas salvo que esos casos no ofrecen un hecho
resolutivo; el SDD exige no inventarlo y se registró la disposición técnica.
[Registro humano](human-answer-review.md). No se atribuye el rol de tech lead ni
revisión real de Cumplimiento al usuario o a Claire ficticia.

## Validation commands

Las mediciones previas son evidencia del28de noviembre; no se presentan como
llamadas nuevas del29. Tests de código no se repitieron innecesariamente cuando
sólo se modificaron documentación/configuración equivalente a la ya evaluada.
Los tests/librerías de aplicación permanecen con los mismos hashes de sesión.

| Comando ejecutado y condiciones | Resultado |
|---|---|
| `services/central-api/.venv/bin/python -m pytest data/pipelines/knowledge/tests -q` (29nov) |PASS,exit0,64tests/2.16s,mocks sin proveedores. |
| `services/central-api/.venv/bin/python /private/tmp/hc-rag-check-f08.py` (29nov) |PASS,exit0,8docs/6ejemplosPython/0linksrotos,4sources/14chunks. |
| `uv run --project services/central-api --no-sync --env-file .env python -c 'from pathlib import Path; print(Path.cwd())'` (29nov,uv0.8.22existente) |PASS,exit0,cwd raíz;no llamadas externas ni claves impresas. |
| uv --env-file con `get_runtime`,`state`,`store.ensure` y `store.payloads` read-only (29nov) |PASS,exit0,14puntos completos,1024/0.42578167,enabledfalse y sin operator key;0writes/0provider calls. |
| `/private/tmp/adk-catalog-wheel-clean/bin/python /private/tmp/hc-rag-full-tests.py` (28nov) |PASS,exit0,751tests y8SKIP por DB/keyrings dedicados. |
| `/private/tmp/adk-catalog-wheel-clean/bin/python /private/tmp/hc-rag-telemetry-eight-tests.py` (28nov) |PASS,exit0,8tests anteriormente omitidos en contexto adecuado;759distintos en conjunto. |
| `/private/tmp/adk-catalog-wheel-clean/bin/python /private/tmp/hc-rag-telemetry-tests.py` (28nov) |PASS,exit0,127tests de telemetría tras corrección autorizada. |
| `/private/tmp/adk-catalog-wheel-clean/bin/python /private/tmp/hc-rag-api-regression.py` (28nov) |PASS,exit0,42knowledge/auth/status en PostgreSQL nuevo. |
| `podman run --rm healthcore-rag-backoffice-test:local sh -ec 'pnpm types:check && pnpm typecheck && pnpm test'` (28nov) |PASS,exit0,73tests Node24,types/schema coherentes. |
| Playwright CLI Chrome `tests/e2e/knowledge.spec.ts`,HC_SYNTHETIC_TESTS=1,loopback13102 (28nov) |PASS,exit0,1test,Axe/keyboard/320/393/768/1350px;fixture de presentación. |
| `services/central-api/.venv/bin/python /private/tmp/hc-rag-acceptance-v2.py` (28nov) |PASS,exit0,Recall1.00/13respuestas;se mantienen salidas reales revisadas. |
| `PYTHONPATH=services/central-api services/central-api/.venv/bin/python /private/tmp/hc-rag-live-api.py` (28nov) |PASS,exit0,ASGI/Qdrant/modelos reales,200/403/healthconcurrente/bound512. |
| Builds locales APIproduction y UItest (28nov) |PASS,exit0,paquete importable,sin secretos en imágenes;sin despliegue. |
| `services/central-api/.venv/bin/python /private/tmp/hc-rag-audit.py` y comparación contra baseline (29nov) |PASS,exit0,protegidos/env/modelos/HEAD/index preservados;hoy sólo documentación/metadata/config no secreta. |
| `git diff --check` (29nov) |PASS,exit0;untracked revisados además del diff Git. |

No se silencian fallos anteriores: telemetría antigua falló también en HEAD
anterior; se corrigió el test con autorización. Ejecución única de toda la suite
con keyrings completos obtuvo758PASS/1FAIL por fixture que exige claves ausentes;
ambas configuraciones se verificaron después por separado,751+8PASS. N01/N03
iniciales fueron rechazos seguros; se ajustó prompt/validador,sin cambiar corpus,
gold,modelos o cutoff,y segunda batería13/13 revisada. Historial en los artefactos.

**NOT RUN hoy:** llamadas nuevas a LLM/reindexación/builds idénticos/pruebas
repetidas sin cambios que las justifiquen;browser→proxy→API→LLM completo bajo carga,
rollback multihost,pruebas con PHI o bases/volúmenes compartidos. No se presentan
mocks como prueba de KPI reales. Commits,push,PR,merge,deployment y aprobación
humana final no realizados ni inferidos de la aprobación del SDD.

## Risks

- Documento A no identificado y exactamente24h no definido; requiere fuente
  revisada/admisión autorizada para resolverlos,no cambio silencioso.
- Máximos del proveedor,pesos,retención/subprocesadores/coste/ubicación legal
  desconocidos;autorización sólo educativa interna. Sin certificación sanitaria.
- Métricas pequeñas,secuenciales;noSLA/no capacidad producción. Validaciones de
  citas y controles no garantizan toda afirmación de un modelo futuro.
- flock exige mismo kernel/filesystem local;no coordinación macOS↔VM/multihost
  acreditada. Imagen local Qdrant/CA requieren preparación correcta en otrohost.
- CLI no tiene rollback automático;pointer no recupera puntos ya limpiados.
- RAG deshabilitado por defecto;sin activación o despliegue implícito.
- Logs/scriptsQA en /private/tmp pueden caducar;resúmenes/pins/métodos permanecen
  en artefactos/documentación. Sign-off humano del hito pendiente.

## Corrective recommendations

Ninguna corrección de código identificada para este scope educativo. Presentar
esta entrega para sign-off humano final conforme a tasksRAG-T09-03. No solicitar
ni ejecutar Git/deploy por inferencia. Cualquier aclaración de las dos lagunas
debe venir en fuentes revisadas y pasar admisión/indexación/evaluación nuevas.

## Final status

**BLOCKED**, exclusivamente para declarar el Hito7 cerrado: falta el sign-off
humano final exigido por AC-RAG-09/tasksF09. F00–F08 y la revisión técnica tienen
checks satisfactorios;no se afirma G09PASS ni certificación,PR o producción.
El resultado no es FAIL por las dos abstenciones documentales ni por el test de
telemetría ya corregido. El trabajo técnico autorizado está preparado para
revisión humana final con evidencia y diff completo.
