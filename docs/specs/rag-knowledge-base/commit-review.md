# Revisión de commits funcionales — validate-delivery

Fecha:2026-11-29. **Task:** guardar los cambios RAG existentes en commits locales
segmentados,según petición expresa del usuario «hagamos los commits,segmentados
por funcionalidad». No autoriza push,PR,producción ni sign-off final del hito.
**Change reference:** feature/rag-knowledge-base,base09cc3ac3ef827b11c3e7d2255bae4a17a43c1af8.

**Files inspected:** CONTEXT/AGENTS,Memory obligatorio/índice/conventions,nueve
Rules según alwaysApply/globs,README/componentes,SDD yrevisión previa completa;
Git staged/unstaged/untracked,código/dependencias/contratos e inspección de los
archivos de cada grupo. Skill validate-delivery leída explícitamente. Se revisa
la autorización de commits como alcance específico:no se convierte el estado
BLOCKED del cierre humano del hito en un impedimento circular para los commits
que el propio ejercicio exige antes del PR/sign-off. No se declara el hito cerrado.

## Separación revisada

1. Corrección del test de telemetría,2líneas previamente aprobadas.
2. Corpus,pins,chunking,indexación,embeddings compartidos ypackaging uv/Docker.
3. Recuperación,generación,query,evaluación ydatasets congelados.
4. Endpoint,permisos,privacidad ycontratos/tipos.
5. UI ypruebas del backoffice.
6. Arranque local Compose/TLS/plantilla;el.env privado queda fuera.
7. Evidencia evaluativa ypreparación del corpus,sin pointer/locks runtime.
8. SDD,diseño,guías yrevisiones finales.

Se prepararon índices Git temporales para verificar las instantáneas intermedias
sin modificar la rama/índice principal. Los README yexports intermedios describen
sólo las capacidades presentes en ese commit;el contenido final del worktree se
preserva yse incorpora en los commits posteriores. No se sobrescribe trabajo.

## Acceptance matrix

| Criterio | Resultado | Evidencia |
|---|---|---|
| AC-01 |PASS|Contexto obligatorio leído en orden,Rules yhash CONTEXT verificado. |
| AC-02 |PASS|Corpus educativo4fuentes,datos sintéticos,no capacidad sanitaria aprobada afirmada. |
| AC-03 |PASS|Paquete data/pipelines,API yUI existentes;packaging coherente en los commits intermedios. |
| AC-04 |PASS|uv/pnpm,commits por responsabilidad,bilingüe yno cambios aMemory/Rules. |
| AC-05 |PASS|Usuario autorizó implementación/protegidos previstos,correccióntelemetría,arranque local yahora commits explícitos. Secretos/protegidos prohibidos no se versionan. |
| AC-06 |PASS|Escaneo porvalores de claves reales sin coincidencias;fuentes SHA íntegras,sinPHI;env yCA local ignorados. |
| AC-07 |PASS|64pipeline,38indexación intermedia,64queryintermedia,751+8API y73UI;logs yresultados estructurados. |
| AC-08 |PASS para commits|Segmentación revisada,instantáneas importables/testadas,datos runtime excluidos;no se reclama entrega académica final. |
| AC-09 |PASS|Lista explícita de archivos porcommit,stage validado contra elgrupo,sin add indiscriminado ni push. |
| AC-10 |PASS|[commit-validation.json](../../../data/eval/rag-knowledge-base/commit-validation.json),logs,plan ydiff verificables. |

## Validation commands

- `services/central-api/.venv/bin/python -m pytest data/pipelines/knowledge/tests -q`:PASS,exit0,64tests.
- `services/central-api/.venv/bin/python /private/tmp/hc-rag-commit-tree-check.py`:PASS,exit0;38tests indexer/64query encheckouts independientes sin repoacadémico vecino.
- `services/central-api/.venv/bin/python /private/tmp/hc-rag-commit-native-regression.py`:PASS,exit0;751base con8omitidos porconfigdedicada ylos8ejecutados después,PASS. Sólo bases nativas nuevas,autenticadas;sin tocar laDB de aplicación.
- `podman run --rm --network none --memory 768m ... healthcore-rag-backoffice-test:local sh -ec 'pnpm types:check && pnpm typecheck && pnpm test --maxWorkers=1'`:PASS,exit0,Node24/73tests;src/tests/contracts actuales montadosRO.
- `git diff --check`:PASS,exit0. Revisión staged verificará fuentes yausencia de secretos antes de cada commit.

Intentos iniciales deQA temporal fallaron porherramientas incompletas yen una
captura best-effort100ms al acceder aPostgreSQL porVM. No se modificaron el
productor ni sus límites;se usaron binarios completos ya cacheados yPostgreSQL
nativa con socket privado. La repetición adecuada pasó;no seocultan esos intentos.
La prueba corpus ahora valida pins ybytes del propio proyecto,sin dependencia
no declarada de una carpeta académica vecina. Fuentes originales sin cambios.

## Risks ycorrective recommendations

Temaoscuro condicionado del enunciado sigue sin implementar;no se declara100%
cumplimiento literal. Se conservan abstenciones DocumentoA/exactamente24h,scope
educativo ylímites/proveedor desconocidos. Sign-off humano del hito después de
entrega ypush/PR requieren pasos distintos. No realizar Gitremoto porinferencia.
Estado publicado ylocks son runtime:se recrean mediante setup explícito,conservar
los archivos locales actuales. Manifest/chunks yresultados curados sí sirven como
evidencia versionada. Ninguna corrección técnica pendiente para estos commits.

## Final status

**PASS**,exclusivamente para crear los commits locales autorizados de la
implementación revisada. No sustituye el sign-off final del hito niaprueba
modooscuro,producción,push oPR. Los resultados anteriores deBLOCKED se referían
alcierre/aceptación humana posterior,que sigue pendiente.
