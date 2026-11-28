# Revisión vigente — PASS

## Tarea y referencia

2026-11-28. Rama `refactor/restore-monorepo-architecture`, baseline `d5d8da4ebec02d9f8d2169236f56ee18def7da59`. Restauración de los dos árboles e integración local de Compose/Next.js, CORS, enlaces, plantillas y guías. Autorización expresa: el desarrollador respondió «confirmo» a corregir y validar ese alcance, dejando los documentos de negocio fuera y sin commits.

El alcance actual amplía la restauración inicial, que exigía conservar rutas/puertos y contenido funcional íntegros. Las excepciones locales aprobadas constan en requirements/design/plan/tasks/migration-map/rollback. No se afirma que main.py, page.js ni el backoffice completo sean byte a byte idénticos. Los documentos de negocio no se borran ni se incluyen en esta entrega.

## Archivos inspeccionados y cambios

Se leyeron CONTEXT, AGENTS, product-context, technology-stack, current-state, convenciones e índices; Rules 01/07/09 siempre activas y 02/03/05/06/08 por ámbito; README raíz/services/uis/docs/scripts y aplicaciones; skill validate-delivery. Se inspeccionaron Git, diff completo, los 176 destinos del manifiesto y archivos nuevos del alcance, configuración, entradas, tests y evidencia.

- Backend → services/central-api; website → uis/website. Los 176 destinos existen; 164 conservan contenido idéntico a la baseline. Locks, Dockerfiles, migraciones0001–0013, auth, DB, lógica de incidencias/Management/inventario y productores de telemetría conservan contenido. Doce destinos cambian: seis README, main.py/CORS, env.example histórico, tres tests de telemetría y page.js/enlaces.
- Compose integra el servicio Next.js existente y Nginx por defecto. Se conservan hostnames internos; se adoptan API8080/web3000/backoffice3001. Defaults de enlaces/telemetría siguen los puertos configurados; BACKOFFICE_URL es base /next, sin sufijo de pantalla. El website tolera una barra final y dispone de fallback local.
- Root / →302 /next con redirect relativo; legado /index.html#/incidents y /management/ preservado. Proxy mantiene401 y private,no-store. CORS sólo development/test, orígenes explícitos8080/3001; producción no activa ese middleware ni emisión libre de tokens.
- Plantillas y README bilingües usan rutas/puertos coherentes; links operativos a frontend/ corregidos. El .env real no se modificó; sus URLs/puertos no sensibles ya corresponden al stack integrado. CORS para otros puertos de UI estática requiere revisión; no hay wildcard.
- Test del contrato descubre docs en ancestros sin asumir profundidad de host, evitando IndexError en /app/tests dentro de Docker. Validación monta docs para comprobar igualdad explícita. Las dos expectativas antiguas de conteos de telemetría y los dos valores E2E afectados conservan contratos/negocio.
- validate_backend.py y validate_browser.mjs son arneses de validación, sin dependencias añadidas al producto. JUnit completo y resumen persistente acompañan este informe.

## Matriz de aceptación

| ID | Estado | Método y evidencia |
|---|---|---|
| AC-01 Contexto | PASS | Fuentes obligatorias/Rules/README efectivamente leídas en la sesión y checkout |
| AC-02 Negocio | PASS | Prototipo sintético; sin capacidad clínica nueva ni afirmación de aprobación real; cuatro documentos de negocio excluidos y conservados |
| AC-03 Arquitectura | PASS | 176 destinos únicos, API central y website en rutas canónicas, backoffice separado y packages/shared intacto |
| AC-04 Rules | PASS | uv/pnpm/locks, README bilingües, sin Rules modificadas; .yaml/Next por defecto son excepciones expresas documentadas a las fuentes históricas |
| AC-05 Protegidos | PASS | Confirmación explícita cubre CORS/infraestructura/plantillas; contexto/Rules/Memory/secretos/migraciones funcionalmente intactos; no commit ni promoción del entorno existente |
| AC-06 Secretos/PHI | PASS | Diff/nuevos del alcance revisados; escaneo limitado de patrones reconocibles sin hallazgos; sólo claves y registros sintéticos en el entorno aislado; valores de secretos no persistidos en evidencia |
| AC-07 Pruebas | PASS | Backend739/739 sin skips; unitarias67/67; E2E19/19; imágenes production/test/web/backoffice, contratos/TypeScript/Nginx/HTTP/visual correctos |
| AC-08 Criterios | PASS | Matriz REQ001–016 siguiente, con excepciones de alcance expresamente aprobadas |
| AC-09 Diff | PASS | Cambios de integración/corrección/evidencia autorizados; docs/company-knowledge-base fuera; sin staging, commits, push, PR ni modificaciones a datos existentes |
| AC-10 Evidencia | PASS | current-validation-results.json, current-backend-tests.xml, arneses, manifiesto, diff y resultados de herramientas de esta sesión |

| REQ | Resultado vigente y evidencia |
|---|---|
| 001/002 | PASS: 176 archivos reubicados, ningún destino faltante; no duplicación de backend/frontend |
| 003 | PASS con excepción local aprobada: suite completa, API/locks/lógica preservados; enlaces/routing/CORS/puertos cambian deliberadamente; visual/teclado verificados |
| 004 | PASS: import app.main y ejecución en imágenes desde /app; sin nuevos hacks de runtime |
| 005 | PASS: contexts/env_file/scripts y guías operativas resuelven destinos; cuatro links de setup corregidos |
| 006 | PASS: OpenAPI de API en ejecución idéntico a baseline,41 paths; permisos, errores y auditoría cubiertos por suite/E2E |
| 007 | PASS:739 pruebas sin omisiones; contrato de docs montado verificado; arnés NullPool sólo en proceso de pruebas para múltiples asyncio.run |
| 008 | PASS con integración aprobada: cuatro imágenes actuales construidas, stack aislado saludable, Nginx renderizado válido; sólo db-init prepara la nueva DB |
| 009 | PASS: README bilingües y plantillas coherentes; fuentes protegidas históricas excluidas según aprobación |
| 010 | PASS: auth/auditoría/almacenamiento/migraciones idénticos; CORS local restringido, producción cerrada y denegaciones probadas |
| 011 | PASS: manifiesto/ensayo de176 rutas originales conservado; procedimiento de retirada de integración actualizado sin downgrade/eliminación de datos |
| 012 | PASS con excepción aprobada: no dependencias/framework/API/lógica de negocio nuevos; cambios locales CORS/UI/Compose y arneses explicitados |
| 013 | PASS: informe/evidencia inicial conservados como historia con enlace al estado actual; Memory/Rules intactos |
| 014 | PASS dentro del alcance: ausencia de referencias operativas antiguas en guías afectadas; nombres de servicios y referencias históricas son vigentes o explicadas |
| 015 | PASS con excepción aprobada: backoffice permanece independiente; integración/enlace legado modificados deliberadamente, paquetes compartidos intactos |
| 016 | PASS: fallos iniciales identificados y resueltos, sin cambiar negocio para ocultarlos; resultado final completo verde |

## Validaciones ejecutadas

Todos los comandos siguientes terminaron exit0 en la ejecución final. Los E2E usan Chrome nativo headless en el host con Node22 para el runner; las aplicaciones se construyen/ejecutan con Node24 dentro de sus imágenes. Python3.12 y dependencias congeladas en imagen. No se introdujeron dependencias.

```sh
podman build --target production -t localhost/hc-monorepo-review-api:20261128 services/central-api
podman build --target test -t localhost/hc-monorepo-review-api-test:20261128 services/central-api
podman build -t localhost/hc-monorepo-review-website:20261128 uis/website
podman build --target build -t localhost/hc-monorepo-review-backoffice-build:20261128 uis/backoffice
podman build -t localhost/hc-monorepo-review-backoffice:20261128 uis/backoffice
```

En el builder del backoffice se montaron tests/config de Vitest read-only en /app; `pnpm types:check && pnpm typecheck && pnpm test`: **67 passed**,7 archivos. Typecheck final repetido tras ajustar E2E también PASS. Nginx: `podman exec hc-monorepo-review-20261128-ec421d-backoffice-1 nginx -t`: PASS.

Stack aislado concreto: proyecto `hc-monorepo-review-20261128-ec421d`, evidencia temporal `/private/tmp/hc-monorepo-review-20261128-ec421d`, API18390/web13390/backoffice13391, volumen propio `hc-monorepo-review-20261128-ec421d_mvp-postgres-data`. compose.env/tests.env contienen exclusivamente valores sintéticos y claves independientes; no se incluyen en Git.

```sh
podman compose -p hc-monorepo-review-20261128-ec421d --env-file /private/tmp/hc-monorepo-review-20261128-ec421d/compose.env -f docker-compose.yaml -f /private/tmp/hc-monorepo-review-20261128-ec421d/images.json config --quiet
podman compose -p hc-monorepo-review-20261128-ec421d --env-file /private/tmp/hc-monorepo-review-20261128-ec421d/compose.env -f docker-compose.yaml -f /private/tmp/hc-monorepo-review-20261128-ec421d/images.json up --no-build -d
```

Se crearon telemetry_validation e inventory_validation_monorepo mediante CREATE DATABASE sólo en ese nuevo PostgreSQL. validate_backend.py comprobó tablas vacías antes de migrar ambas0001–0013. La ejecución inicial falló por ruta de test Docker, seed de referencias no invocado y claves regionales del arnés contaminando fixtures; corregidos sin cambio de negocio. El seed se invoca explícitamente y tests.env usa modo US + claves generales/resource independientes, sin regionales ambientales; las fixtures shared crean sus propias claves regionales. Telemetría del stack de E2E tiene keyrings sintéticos completos y ningún colector externo.

```sh
podman run --rm --network hc-monorepo-review-20261128-ec421d_default --env-file /private/tmp/hc-monorepo-review-20261128-ec421d/tests.env -v /Users/arkaitz.bregel/personales/4geeks/4geeks-aiengineering/docs/specs/monorepo-architecture-restoration:/validation:ro -v /Users/arkaitz.bregel/personales/4geeks/4geeks-aiengineering/docs/telemetry:/docs/telemetry:ro -v /private/tmp/hc-monorepo-review-20261128-ec421d:/evidence localhost/hc-monorepo-review-api-test:20261128 .venv/bin/python /validation/validate_backend.py --prepared
```

Resultado: **739 passed in18.19s**, sin skips/warnings. --prepared permite continuar estas bases aisladas tras un fallo del arnés; no limpia tablas. En una instancia nueva omitir ese flag. NullPool se aplica exclusivamente a la ejecución de pytest, no a la API desplegable.

Para los E2E, se cargó `python -m app.inventory.demo` sólo en healthcore_review del stack nuevo:6 aperturas sintéticas. Desde uis/backoffice:

```sh
HC_SYNTHETIC_TESTS=1 BACKOFFICE_TEST_TELEMETRY_ENABLED=true BACKOFFICE_TEST_URL=http://localhost:13391 BACKOFFICE_TEST_API=http://localhost:18390 /opt/homebrew/opt/node@22/bin/node node_modules/@playwright/test/cli.js test --output=/private/tmp/hc-monorepo-review-20261128-ec421d/playwright-final
```

Resultado: **19 passed in19.1s**. Las fallas del primer intento correspondían a dos expectativas antiguas de configuración y ausencia del demo requerido; resueltas. Validan acceso, roles, firma inválida, alcance regional, auditoría, duplicados, recuperación y Axe/reflow a320/393/768/1350px.

```sh
/opt/homebrew/opt/node@22/bin/node docs/specs/monorepo-architecture-restoration/validate_browser.mjs http://localhost:13390 http://localhost:13391 http://localhost:18390 /private/tmp/hc-monorepo-review-20261128-ec421d/visual
node --experimental-default-type=module scripts/test_caching_frontend.mjs
python3 scripts/caching_inventory.py
git diff --check
```

Resultado:9 grupos HTTP/browser PASS, sin pageerror; defaults Compose también verificados con fallback.env sin URLs explícitas, siguiendo puertos13391/18390;41 paths OpenAPI iguales, CORS orígenes revisados aceptados/untrusted rechazado,302 relativo correcto, seis entradas Next/legado200 y proxy401/private,no-store. Imágenes de portada cargadas, enlaces reales abren incidencias/Management, skip/Enter y reflow a1350/393/320px. Se inspeccionaron visualmente capturas desktop1350, móvil393 y Management320: contenido legible, sin desbordamiento; el skip visible durante el recorrido de teclado conserva su presentación existente. Proxy/cronología401/422/403/200/503 y48 operaciones del inventario estático PASS.

Contenedor adicional sin DB con APP_ENVIRONMENT=production: se comprobó ausencia de CORSMiddleware y self_issued_token_endpoint_enabled=false, exit0. Whitespace y hashes finales PASS; auth/DB/migraciones/productores e inventario funcional intactos.

## Preservación del entorno y riesgos

Se verificaron nombres/labels del volumen existente `healthcore-inventory-validation_mvp-postgres-data`, com.docker.compose.project=healthcore-inventory-validation. La identidad depende de proyecto+volumen. Ese volumen no se montó en ninguna validación; los contenedores existentes permanecen detenidos. No se promete que cualquier -p reutilice esa base. El proyecto por defecto conserva la identidad verificada.

Prototipo sintético pre-MVP: PASS no certifica HIPAA/UK GDPR ni autoriza piloto/producción. No cambió privacidad, retención, auditoría ni transferencias. Emulación móvil y Axe no sustituyen revisión de lector de pantalla/dispositivo real. Capturas y entornos /private/tmp pueden caducar; JUnit/resumen/arneses quedan en el repo. La revisión del volumen verifica identidad/aislamiento, no una restauración de backup de los datos existentes. Docs/company-knowledge-base sigue fuera, conservado sin validar sus afirmaciones de negocio.

## Recomendaciones y estado final

Revisión final:224 archivos del alcance inspeccionados con escaneo limitado de patrones de secretos sin hallazgos; ningún link relativo roto en los README modificados; git diff --check PASS. Sin correcciones pendientes dentro del alcance autorizado. Preparar dos bloques coherentes: reubicación y referencias, e integración Compose/UI/CORS/plantillas con tests/evidencia correspondientes; mantener excluidos los cuatro documentos de negocio. Cada commit debe ser coherente y tener aprobación expresa; durante esa validación previa no se realizó staging, commit, push, PR ni despliegue del entorno existente.

**PASS** para restauración e integración sintéticas autorizadas. El estado actual sustituye al PASS histórico para este diff; no amplía autorización a operaciones posteriores.


## Preparación de los commits autorizados

Tras el PASS, el desarrollador respondió «hazlo» a crear dos commits, sin push. El primero, `009861d`, conserva el Compose.yml/override anterior con build contexts corregidos y todo código de aplicación original; incorpora la reubicación y referencias/tests necesarios. Se validó la instantánea exacta exportada del índice:739/739 pruebas sobre dos bases nuevas, sin skips; build del website (mismo imageID de baseline), Compose/override config, proxy/cronología, inventario48 operaciones, links de README y diff check PASS. Una primera repetición en las bases ya usadas encontró incidencias sintéticas acumuladas; la base nueva resolvió el requisito de aislamiento sin cambiar la prueba. La revisión validate-delivery del primer índice terminó PASS.

El segundo commit incorpora la integración local, guías/plantillas, CORS/UI y evidencia vigente; su contenido de producto coincide con el que superó739 backend,67 unitarias,19 E2E y revisión visual/HTTP. Se mantiene la exclusión de docs/company-knowledge-base. Los campos staged_files/commits_created del JSON describen la fase de validación previa, no el estado posterior de Git. No se autoriza ni realiza push.
