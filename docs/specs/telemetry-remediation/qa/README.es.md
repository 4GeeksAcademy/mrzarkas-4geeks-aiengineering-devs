# Validación aislada reproducible

Reporting HTTP: `--reporting-api` prueba ASGI/lifespan/worker real, registro de
controles, JWTscopes, JSONnumérico exacto,202/idempotencia/poll/recovery; full lo
incluye en fixtures vacías. `--prepared --reporting-replay` verifica recibo histórico
tras expirar ventana. Reloj server sóloQA, sin input HTTP de reloj/control.0023
solicitudes/registro. No repetir pruebas de meses poblados ni desplegarvolúmenes.

Publicación: `--publication` prueba publisher/leases/fencing con fixtures QA vacías;
`--full` lo integra en otra instancia nueva.0022 sólo destino/metadata mensual.
El helper declara cobertura sintética explícita y reconcilia inventario conocido,
nunca deduce operación real del silencio/capturas. Reutiliza meses de fixtures
sintéticas sin modificar histórico; no repetir suite sobre fixtures ya usadas.

Transformación: `--transformation` ejecuta golden puro y salida/fallos/restart en
meses vacíos; `--metrics` sólo comprobaciones puras, compatible con `--prepared`.
El full integra ambos.0021 crea checkpoint/staging de salidas, no publicación.
La fixture de coste debe usar texto canónico del extractor, incluida notación
científica cuando corresponda; la salida conserva Decimal exacto.

Extracción/staging: `run_validation.py "$HC_TEL_STATE" --extraction` comprueba
staging de entradas en fixtures mensuales vacías; `--full` las integra en toda la
regresión sobre otra instancia vacía. Migración0020 sólo crea auxiliares reporting.
Fuentes/receipts son sintéticos, lectura READ ONLY y protección de histórico
Inventory activa. La comparación golden usa valores de snapshots verificados,
sin UPDATE/DELETE del histórico de negocio inmutable.

Cierre de fuentes: `run_validation.py "$HC_TEL_STATE" --closure` ejecuta los
tests y migración0019 en bases QA inicialmente vacías; XML en
`business-performance-pipeline/source-closure-tests.xml`. Para repetir toda la
prueba, usar datos nuevos: las fixtures mensuales se conservan. Hechos enero2027
y receipts marzo2027 usan reloj sintético explícito sin alterar dominio/host.
`--prepared --closure-ack` añade fixture de julio para perder el ACK después de
commit real; XML separado `source-closure-ack-tests.xml`. No reutilizar ese julio
para otra ejecución. Los controles son evidencia sintética explícita, no
atestaciones operativas. No se activa endpoint HTTP ni schedule.

Crear PostgreSQL16 tmpfs etiquetado con el start_database.py existente y pasar su ruta privada a run_validation.py. Nunca leer .env ni montar volúmenes previos. `--full` ejecuta regresión completa en bases nuevas sintéticas; `--prepared` aplica nuevas migraciones sólo en las bases de este QA y ejecuta comprobaciones enfocadas. XML queda en este expediente. Comandos y límites en [README.md](README.md).

`live_validation.py` crea otra base sintética, comprueba actualización con un histórico0014 y arranca Uvicorn temporal. Ejecuta entrada/salida por HTTP, producción técnica, lotes/replay/conflicto y compara el reporte con SQL independiente. Cierra su servidor. No equivale a validación en navegador/DevTools.

verify_legacy_upgrade.py verifica Item/Lot/Movement existentes. live_validation.py --browser verifica Next/Chrome/SQLreal; requiereNode24 enPATH/HC_NODE_BINARY y bindings nativos ya bloqueados. Usa copia temporal, sync-assets y reenvío de dosrutasNginx alAPIreal conPlaywright, sinstub. No borra node_modules ni modifica.next/env/AGENTS delworkspace. Sinsecretos/traces/capturas. AvisoNext observado se reintentauna vez sinupgrades; revisiónseguridad separada.

`live_validation.py --coverage` compara hechos de Inventory con capturas en un snapshot regional de sólo lectura y guarda contadores en business-source-coverage.json. Distingue metadata legacy incompleta; no prueba completitud global de caducidad ni intentos rechazados.

HC_VALIDATION_NODE_MODULES permite una instalación congelada externa y limpia; el runner verifica la versión de Next contra package.json. Para build Turbopack los módulos deben estar dentro de la raíz temporal, no enlazados desde fuera.

`live_validation.py --outbox-restart --browser --coverage` inyecta un fallo sintético
de publicación en la primera API, comprueba pendientes comprometidos, reinicia otro
proceso real sobre la misma base QA y verifica entrega sin repetir movimientos.
Después ejecuta Chrome/SQL y cobertura con Next bloqueado. Sin datos ni estado compartidos.

El reinicio de cinco tipos usa un reloj sintético sólo del scanner un día adelantado
en ambos procesos: una fecha existente a31d entra en ventana, sin lecturas de stock
ni editar la fecha. El dominio mantiene su reloj. Es simulación explícita de pruebas,
no configuración productiva ni calendario empresarial aprobado. Luego verificaChrome/SQL.
