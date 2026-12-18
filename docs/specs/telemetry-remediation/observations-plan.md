# Captura durable de observaciones — siguiente incremento

2026-12-17. El usuario solicita continuar después de identificar como pendientes
caducidades e intentos rechazados. Se extiende el outbox existente a esos dos tipos.
No se reconstruyen observaciones pasadas ni se certifica completitud de un mes.

1. Migración nueva0018: ampliar el CHECK de tipos a los cinco nombres aprobados y
   añadir checkpoint regional para un escaneo acotado. Conservar migraciones anteriores,
   tablas de negocio, ocho columnas y tres índices de telemetry_events.
2. Intento stock directo: reconocer sólo los casos del detector existente, revalidar
   capacidad/alcance/item/clínica/país y guardar la observación antes de devolver422.
   Sin cuerpo, valorstock, motivos ni actor en el payload. Si la captura habilitada
   no se puede guardar,503 saneado; solicitudes no autorizadas no crean eventos.
3. Caducidad: ventana0..30dUTC y stockpositivo, fecha de lote sobre artículo, primera
   observación porproducto/lote/clínica/mes. Registro en transacción de movimiento,
   consultas autorizadas y escaneo periódico. Adoptar flags ya persistidos sin alterar
   su primera fecha/cantidad. Identidad estable y ONCONFLICT para carreras.
4. Escaneo interno sólo development/test y país habilitado: máximo100 candidatos por
   página; checkpoint en la misma transacción que las capturas, sin tocar stock.
   Excluir historial con país desconocido/mixto. Pausa60s tras una pasada; continuar
   páginas en el siguiente tick y retomar tras reinicio. Last-completed no equivale
   a un snapshot global ni a completitud retrospectiva.
5. Publicador/ledger existentes para los cinco tipos. Pruebas PostgreSQL de permisos,
   fallos, rollback, unicidad mensual, precedencia/ventana, scan sin lecturas, carreras,
   reinicio y regresión; README bilingües y revisión final.

Sin dependencia, endpoint, cambio de permisos, datos reales, configuración compartida,
ETL/Prefect, calendario inventado ni firma de Claire. El éxito se limita al incremento
sintético habilitado; calendario, reapertura y gobernanza real permanecen pendientes.

La captura de cambios de expiry_date se añade a la transacción de catálogo existente,
para no perder un riesgo si el stock se consume antes del siguiente tick. No devuelve
stock al administrador de catálogo ni cambia permisos. Para probar el avance del tiempo
sin esperar un día, el QA usa sólo en el scanner un reloj sintético un día adelantado;
movimientos y rutas normales mantienen el reloj real. Ese reloj no es configuración
ni un parámetro HTTP del producto.
