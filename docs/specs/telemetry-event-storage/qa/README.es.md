# QA aislado de almacenamiento de telemetría

Los adaptadores conservan los harnesses ejecutados con rutas relativas al
checkout. Usan dependencias/imágenes existentes,datos sintéticos y contenedores
PostgreSQL nuevos etiquetados con tmpfs. No leen `.env`,montan volúmenes DB previos
ni modifican frontend. El estado de conexión contiene secretos efímeros: queda
en un archivo temporal0600 que nunca debe imprimirse ni entrar en Git.

Desde la raíz,con Podman y el virtualenv existente de API:

```sh
services/central-api/.venv/bin/python docs/specs/telemetry-event-storage/qa/start_database.py
HC_TEL_STATE=/ruta/impresa/por/start_database/connection.json
services/central-api/.venv/bin/python docs/specs/telemetry-event-storage/qa/run_backend.py "$HC_TEL_STATE" --full
```

Cada suite completa necesita un contenedor nuevo: los tests históricos esperan
tablas de negocio inicialmente vacías. La preparación rechaza una DB poblada;
`--prepared` omite preparación y roundtrip destructivo de la tabla vacía. Nunca
sortear esta protección con bases compartidas. El runner exige cero skips y
escribe `backend-tests.xml`; guardar evidencias previas antes de repetir. NullPool
sólo adapta el proceso de regresión legacy a sus múltiples `asyncio.run`; las
pruebas de almacenamiento verifican explícitamente el pool de aplicación.

Finalizar primero la regresión con carga DB para no interferir en los deadlines
de100ms de productores anteriores. El E2E crea una DB/red distintas usando
fuentes en solo lectura e imágenes existentes de backend/Next/Nginx:

```sh
services/central-api/.venv/bin/python docs/specs/telemetry-event-storage/qa/start_e2e_stack.py "$HC_TEL_STATE"
node docs/specs/telemetry-event-storage/qa/browser_e2e.mjs "$HC_TEL_STATE"
services/central-api/.venv/bin/python docs/specs/telemetry-event-storage/qa/observe_database.py "$HC_TEL_STATE"
services/central-api/.venv/bin/python docs/specs/telemetry-event-storage/qa/cleanup.py "$HC_TEL_STATE"
```

El harness browser requiere Node20+ compatible,Playwright existente y Chrome
instalado. Next probado usa Node24; el harness utilizó el Node22 instalado. Los
scripts no instalan paquetes. Chrome usa un perfil headless temporal sin
traces/video/capturas. Se registran in/out en Next y captura técnica en legacy;
el observador independiente verifica saldo4,identidad exacta de eventos y tags
permitidos. No corrige el origen interno anunciado por config de captura general
de Next.

Para continuar una red QA ya preparada,`start_e2e_stack.py` admite su nombre como
segundo argumento después de verificar que pertenece a esta ejecución. No usar
esa opción con redes ajenas. Cleanup sólo detiene recursos etiquetados y con
prefijo creados por las pruebas; servicios/volúmenes compartidos quedan intactos.

Guía inglesa: [README.md](README.md). Evidencia y limitaciones:
[implementation-status.md](../implementation-status.md).
