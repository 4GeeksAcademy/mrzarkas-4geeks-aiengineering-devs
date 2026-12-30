# Reproducción de la validación sintética

La ejecución vigente usa Python3.12.11, Prefect3.9.5 y PostgreSQL16.2. El paquete externo de data se incluye en la rueda de central-api mediante el hook Hatch existente. No se añadieron dependencias, no se modificó uv.lock y no se leyó el .env de la raíz.

## Aislamiento y preparación

Crear un cluster PostgreSQL nuevo en un directorio privado temporal, escuchando únicamente en127.0.0.1 y un puerto libre. Utilizar una contraseña aleatoria guardada fuera del repositorio con permisos600. Antes de cualquier migración, comparar `SHOW data_directory` con el directorio creado: abortar si no coincide. No usar el PostgreSQL de Compose ni bases/volúmenes compartidos.

Crear cuatro bases independientes: `telemetry_validation`, `inventory_validation_storage`, `telemetry_storage_upgrade` y `orchestration_validation`. Aplicar Alembic head0026 y los seeds sintéticos existentes de catálogos y referencia en cada una. Los helpers de integración crean además bases `bpp_validation_<UUID>` y verifican su propiedad antes de limpiarlas. La nueva migración se probó con datos diagnósticos y su downgrade rechaza una tabla poblada.

Preparar el entorno privado del proceso: `APP_ENVIRONMENT=test`, `RAG_ENABLED=false`, `HC_TELEMETRY_STORAGE_ISOLATED=1`, las tres URL de DB correspondientes a los fixtures existentes y claves de prueba aleatorias para JWT/telemetría. No imprimir esos valores. Establecer `BPP_CACHE_DIRECTORY` y `PREFECT_HOME` en directorios privados del cluster de QA; `PREFECT_API_URL`/`PREFECT_API_KEY` vacíos; analytics y logging to API false; persistencia de resultados por defecto false. Los resultados cacheables establecen su persistencia explícitamente.

Refrescar sólo la instalación existente de healthcore-central-api desde una rueda normal del checkout, sin dependencias nuevas. La prueba del comando raíz comprueba el paquete instalado: `PYTHONPATH` del proceso CLI contiene sólo la rueda y un sitecustomize de QA que fija2027-03-01; no sustituye el paquete por src. Ese reloj es exclusivamente una fixture de prueba; no existe un parámetro de reloj artificial en el producto.

## Suite y comandos observados

Desde el Python configurado, con `PYTHONPATH` de central-api, sus tests y el paquete src para los tests del checkout, desactivar la lectura de.env antes de importar la aplicación. Los tests históricos usan múltiples `asyncio.run`; el harness utiliza NullPool por defecto, conservando los pools explícitos y el pool propio del worker.

```python
from app.core.config import Settings
Settings.model_config['env_file'] = None
import sqlalchemy.ext.asyncio as sa
from sqlalchemy.pool import NullPool
original = sa.create_async_engine
sa.create_async_engine = lambda *a, **k: original(*a, **dict({'poolclass': NullPool}, **k))
import pytest
raise SystemExit(pytest.main([
    '-q', '-p', 'no:cacheprovider',
    '--junitxml=<ruta-privada-o-expediente-autorizado>',
    '<monorepo>/services/central-api/tests',
]))
```

Harness realmente ejecutados durante esta sesión, conservados fuera del repositorio:

| Comando | Resultado | Artefacto |
|---|---|---|
| `python3 /private/tmp/hc_bpp2_validated_run.py` | exit0,1079passed,302.00s | resilience-validated-tests.xml |
| `python3 /private/tmp/hc_bpp2_cancellation_validate.py --prepared` | exit0,1passed,7.68s | threaded-cancellation-tests.xml |
| `python3 /private/tmp/hc_bpp2_threaded_validate.py --prepared` | exit0,37passed,13.37s | threaded-api-tests.xml |
| `python3 /private/tmp/hc_bpp2_final_validate.py` | exit0,1077passed,355.56s; revisión anterior del worker | resilience-final-tests.xml |

Los scripts temporales contienen la preparación y selección descritas; no son una dependencia del producto. `--prepared` se utiliza únicamente tras verificar que el cluster propio ya está migrado. Los XML vigentes no tienen fallos ni omisiones. El caso adicional de cancelación se añadió después de iniciar la suite completa y se ejecutó por separado; no está incluido en sus1079casos.

Smoke realmente ejecutado desde raíz, contra la rueda instalada:

```sh
services/central-api/.venv/bin/python data/pipelines/pipeline.py --help
uv run --project services/central-api --frozen --no-sync python data/pipelines/pipeline.py --help
git diff --check
```

El binario uv disponible en la sesión estaba en la caché local; se ejecutó con cache temporal privado. `--no-sync` evita una sincronización adicional de dependencias. El comando Python real con país/mes y el comando sin argumentos mediante `BPP_COUNTRY=US` se verificaron en las pruebas de CLI, con publicación SQL y fuente intacta.

Después de revisar XML y sanitizar contraseñas, detener sólo el cluster creado mediante `pg_ctl -D <directorio-propio-verificado>/data -m fast stop`. Conservar archivos privados fuera del repositorio; no borrar bases, volúmenes o archivos del usuario. La validación no inicia servicios compartidos, no despliega y no modifica el calendario operativo.

## Reejecución del cierre posterior

Tras la autorización del validador compartido, se reconstruyó la rueda y se reinstaló únicamente healthcore-central-api offline/no-deps. `python3 /private/tmp/hc_bpp2_closure_calendar.py --prepared` pasó6casos en48.88s; `python3 /private/tmp/hc_bpp2_closure_full.py --prepared` pasó1086casos en403.22s sin fallos ni omisiones. El caso real_clock del E2E no sustituye clock.now: procesa noviembre2026mediante CLIraíz, SQL y HTTP de las mismas publicaciones, para US/UK. El2027QAse conserva como segundo caso.

La nueva política UTC es interna y explícita; la fuente conserva2027por defecto. OpenAPI se comparó con una extracción privada de HEAD y sigue idéntico. El cluster propio continúa arrancado porque la revisión automática rechazó su parada incluso con autorización posterior; la limpieza manual exacta está en closure-progress.md. No repetir la operación mediante una vía alternativa.

Resolución posterior: el usuario realizó la parada manual y confirmó «hecho». postmaster.pid ausente y el último log de apagado verifican el cierre del cluster; closure-cleanup-check.json. El bloqueo operativo anterior está resuelto.
