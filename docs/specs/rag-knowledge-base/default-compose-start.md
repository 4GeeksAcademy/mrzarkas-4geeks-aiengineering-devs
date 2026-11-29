# Arranque local predeterminado con RAG — 2026-11-29

## Task y autorización

El usuario retiró los contenedores de revisión y pidió que `podman compose up -d`
levantara la aplicación con RAG disponible. Esta instrucción autoriza configurar
y validar el arranque local; no autoriza producción,PHI,commits,push ni PR.
El sign-off humano del Hito7 sigue siendo independiente.

## Change reference y archivos inspeccionados

Rama feature/rag-knowledge-base,HEAD09cc3ac3ef827b11c3e7d2255bae4a17a43c1af8.
Contexto obligatorio leído en orden; índices/conventions,Rules01–09,README y
arquitectura/API/UI/pipeline consultados. Se revisaron Git y todos los cambios
preexistentes. CONTEXT/Memory/.agents y cuatro fuentes sin modificaciones.
Archivos de este alcance: docker-compose.yaml,.env privado,.env.example,README
bilingües raíz/API/UI/pipeline,rag-design,estado/evidencia y nuevo test opt-in
uis/backoffice/tests/e2e/knowledge-live.spec.ts. Sin cambios a migraciones,roles,
contratos o código del pipeline/API. Skill validate-delivery leída explícitamente.

## Resultado y funcionamiento

Desde la raíz:

```sh
podman compose up -d
```

Usa .env raíz,RAG_ENABLED=true y puertos8080/3000/3001. No requiere proyecto,
env-file,perfil u override temporal adicionales. pull_policy:build reconstruye
servicios de aplicación con caché;COMPOSE_PARALLEL_LIMIT=1 serializa builds.
El intento inicial falló por OOM confirmado en la VM2GB al compilar ambas Next
simultáneamente. Se limitó la concurrencia,sin ampliar/borrar la VM,y el mismo
comando terminó conexit0. No se presenta el primer intento comoPASS.

Qdrant1.16.2 ahora es servicio por defecto,con /readyz healthcheck implementado
mediante bash/TCP,sin curl añadido ni claves en el comando. API espera Qdrant
saludable al arrancar;su endpoint /health en ejecución no consulta Qdrant.
La clave de operador permanece exclusivamente en Qdrant/indexador;backend
recibe sólo read-only. Se mantienen TLS,corpus/state/CA RO y límites del pipeline.
No hay setup/indexación automática.

Se reutilizan los volúmenes existentes:

- PostgreSQL: healthcore-inventory-validation_mvp-postgres-data,identidad del proyecto predeterminado original.
- Qdrant: healthcore-rag-validation_rag-qdrant-data,externo explícito y ya indexado;override RAG_QDRANT_VOLUME_NAME disponible.

El volumen hc-monorepo-review-20261128-ec421d_mvp-postgres-data sigue conservado,
pero no es la base del proyecto por defecto. No se borraron/reinicializaron
volúmenes ni colecciones. Alembic actual0013 yseeds idempotentes del db-init.
No se cambiaron las cuatro variables de modelos ni credenciales existentes.
Un host nuevo sin volumen/índice/claves debe prepararlos explícitamente;la
configuración no inventa un índice ni permite uso clínico. Plantilla mantiene
RAG_ENABLED=false para ese caso no preparado.

## Acceso

| Servicio | URL |
|---|---|
| Web | http://localhost:3000 |
| Backoffice | http://localhost:3001/next |
| Consultas | http://localhost:3001/next/knowledge |
| Swagger | http://localhost:8080/docs |

Obtener JWT de desarrollo en Swagger POST/auth/tokens,p.ej.actor sintético
00000000-0000-4000-8000-000000000123 yroleadmin. Pegaraccess_token en JWTde
desarrollo,Conectar,Pregunta,Consultar. No compartir tokens en chat/logs.
Admin,technology yresponsibleArea patientAccess son los permisos existentes
aprobados;no se desactiva autenticación para acceder. Sólo políticas educativas.

## Acceptance matrix — validate-delivery

| Criterio | Resultado | Evidencia |
|---|---|---|
| AC-01 |PASS|Lecturas obligatorias/hash CONTEXT antes de operaciones,baseline yGit. |
| AC-02 |PASS|Sólo ejercicio educativo,factores US/UK yPHI preservados,sin aprobación clínica ficticia. |
| AC-03 |PASS|Compose raíz,API ybackoffice existentes,sin nuevas aplicaciones. |
| AC-04 |PASS|uv/pnpm,RULES,docs bilingües,datos derivados separados,sin cambios aMemory/Rules. |
| AC-05 |PASS|Última petición autoriza arranque/config local;secretos/corpus/migraciones preservados. |
| AC-06 |PASS|Sin credenciales en diff/imagen/UI,revisión por valores reales,fixture educativo sin pacientes. |
| AC-07 |PASS|Up exit0 tras corregir OOM,64offline,TypeScript y1Chrome→Nginx→Next→API→Qdrant→modelos reales PASS. |
| AC-08 |PASS para arranque|Comando exacto,puertos pedidos,RAGtrue,índice14/1024 yconsulta UI real200. |
| AC-09 |PASS|Cambios limitados al arranque/doc/test,evidencia yflaglocal;resto preexistente preservado. |
| AC-10 |PASS|Artefacto default-compose-start.json,comandos/outputs/hash ylimitación deVM explícitos. |

## Comandos y evidencia

- `podman compose config --quiet`:PASS,exit0,sin secretos impresos.
- `podman compose up -d`:primer intentoFAIL porOOM;segundoPASS,exit0 con límite1 en.env.
- `podman compose ps` yinspect selectivo:API,DB,Qdrant,web,Next saludables;Nginx en ejecución;puertos8080/3000/3001.
- `podman compose exec -T backend uv run --no-sync alembic current`:PASS,0013_inventory_flows(head).
- `get_runtime/state/store.payloads` desdebackend:PASS,RAGtrue,14puntos completos,dim1024,cutoff0.42578167,sin operator key.
- `services/central-api/.venv/bin/python -m pytest data/pipelines/knowledge/tests -q`:PASS,64/2.09s,proveedores mocks.
- `pnpm --dir uis/backoffice typecheck`:PASS,exit0;hostNode18avisaengine,aplicaciónNode24 compilada/servida correctamente.
- Chrome opt-in `knowledge-live.spec.ts`:PASS,1test/6.7s;respuesta E01 vía todos los servicios reales,200/3.667s,Fuentes válidas ysin local/sessionStorage/cookies;desconexión limpia.
- `git diff --check` ypreservación/escaneo:PASS,env/modelos originales preservados,0staged.

Prueba E2E real opt-in,desdeuis/backoffice:

```sh
HC_SYNTHETIC_TESTS=1 HC_KNOWLEDGE_LIVE=1 \
BACKOFFICE_TEST_URL=http://127.0.0.1:3001 BACKOFFICE_TEST_API=http://127.0.0.1:8080 \
/opt/homebrew/opt/node@22/bin/node node_modules/@playwright/test/cli.js test tests/e2e/knowledge-live.spec.ts
```

Una embedding yuna generación reales,contenido sólo educativo,JWT sólo enmemoria;
trace/video/screenshots deshabilitados. Noejecutar sinopt-in ni conpacientes.
Resultados [default-compose-start.json](../../../data/eval/rag-knowledge-base/default-compose-start.json).
Logs privados temporales:/private/tmp/hc-rag-default-up.log,
hc-rag-default-up-sequential.log,hc-rag-default-browser-result.json.

## Riesgos y recomendaciones

Primer build puede tardar por descargas/caché. COMPOSE_PARALLEL_LIMIT1 es adecuado
para la VM local2GB;no implica capacidad deproducción. Imagen Qdrant local yvolumen
externo ya preparado son prerequisitos. Noindexar nativamente mientras lectores
VM estánactivos por límiteflock entrekernels. NoSLA ni certificación regulatoria.
G09 delhito requiere todavía sign-off humano;no se deriva delarranque local.
Ninguna corrección pendiente identificada para esta petición dearranque.

## Final status

**PASS**,exclusivamente para arranque local autorizado conRAG por comando normal.
Noequivale asign-off delhito,producción,commit,push oPR.
