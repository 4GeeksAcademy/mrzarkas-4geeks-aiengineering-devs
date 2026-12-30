# PR draft — Business Performance Pipeline · Parte 3

Preparación para revisión; no PR creada ni URL existente. Commit/push/PR requieren
autorización posterior expresa. Mensaje exigido reservado para el incremento
coherente del refactor, conforme a la estrategia incremental:

`feat: refactor business performance pipeline into subflows, add unit tests, and add reporting dashboard`

## Objetivo y cambios

El pipeline ya tenía tres subflows y un pack Markdown, pero no intercambiaba
explícitamente sus resultados ni ofrecía la suite unitaria raíz y dashboard del
enunciado. El coordinador valida/transmite conteos y UUID de ejecución; cuatro
tasks usan las mismas fórmulas puras que el cálculo directo/cacheado. La nueva
página `/next/reporting` consume sólo el GET mensual persistido en PostgreSQL.

## Arquitectura y KPIs

Extract→transform→load existentes con checkpoints y marker PostgreSQL; cache/retry/
leases/cancelación/observabilidad conservados. Supply Cost per Clinic, Supply
Consumption Volume, Critical Stockout Frequency y Expiry Risk Count mantienen
fórmulas, Decimal exacto y clínica-mes. US/USD y UK/GBP separados. No eventos
serializados en Prefect ni cálculo duplicado en JavaScript. Proxy limitado al GET
mensual y roles/scopes actuales; backend DTO/auth/ingesta/analysis intactos.

## Validación y evidencias

Resultados reales y límites en `data/pipelines/PIPELINE_PRODUCTION_REPORT.md`:
unitarias raíz, integración, regresión completa, contratos de hijos, CLI→SQL→HTTP
para12clínicas9US/3UK, types/test/build Next y E2E Chrome/accesibilidad. Captura y
respuesta mensual en este expediente. Comparación con cálculo de main conserva
valores/output_hash; fuente sin cambios durante el ETL.

## Instrucciones

En el Python3.12 existente configurado: `python -m pytest tests/pipelines/test_pipeline.py`.
CLI literal `python data/pipelines/pipeline.py` requiere BPP_COUNTRY, configuración
privada, controles sintéticos y PostgreSQL aislado. Reinstalar sólo el paquete
propio de API después de modificar el paquete externo data, conforme a su README.
Backoffice: `pnpm types:check`, `pnpm typecheck`, `pnpm test`, `pnpm build` con las
versiones del lockfile. E2E reporting requiere servidores QA loopback y fixture
privada de tokens, nunca comprometida; invocar `pnpm exec playwright test reporting.spec.ts`.

## Límites

Sólo prototipo sintético. Sin aprobación clínica, HIPAA/UK GDPR, piloto/producción,
Cloud ni calendario operativo ampliado. Instalaciones/servidores QA separados del
workspace y stack compartido. Cache/evaluación opcionales ya existentes conservadas;
ninguna mejora opcional nueva seleccionada. Se conserva el fallo inicial de arnés
E2E y su corrección de selección/accesibilidad. No merge automático.

El diff revisado incluirá módulos/tasks, suite raíz, página/tests/proxy/tipos UI,
README bilingües, diseño/SDD y evidencias permitidas. pipeline.py ya existe en el
árbol y permanece intacto: no se modifica artificialmente para aparecer en diff.
El briefing original no rastreado queda fuera del staging. URL al tech lead sólo
tras creación y permiso explícito de comunicación.

## Autorización Git posterior

El desarrollador autorizó commits, push y PR contra main tras esta revisión.
Ver [registro de autorización](git-authorization.md). Las restricciones de Git
anteriores describen la fase previa; el merge y el despliegue no están autorizados.
