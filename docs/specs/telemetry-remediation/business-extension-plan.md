# Incremento aprobado — fuentes de suministros

1. Migración0016 aditiva nullable en Item/Lot/Movement y snapshot de cantidad en ThresholdTransition; sin backfill ni edición de migraciones anteriores.
2. DTOs/servicio: fechas/categoría, costeDecimal/moneda/department/vendor, snapshots históricos y validación de combinaciones. Mantener requests antiguos.
3. Catálogo servidor1.4.0 para inbound_order_created, outbound_order_created, stock_threshold_triggered, direct_stock_edit_rejected, supply_expiry_flagged. Envelope y allowlist cerrados; mapper independiente, ledger existente y eventId determinista de hecho. Nunca aceptar hecho de dominio desde navegador.
4. Hooks post-commit y lecturas autorizadas; conservar colas/contratos1.3.0 y permisos. Best-effort acotado, sin impedir operación de negocio; fallos no equivalen a fuentes completas. Caducidad por observación real, no inventar históricos.
5. UI existente: inputs de categoría/fecha, coste/moneda/departamento/proveedor; refrescar sólo contratos afectados. Pruebas PostgreSQL reales de productores/rollback/histórico/US-UK/caducidad/replay, frontend y E2E.
6. Reconciliar documentación y validar entrega. Sin modificar MemoryBank/Rules/contexto/env/CI/despliegue, sin pipeline ni datos reales.

Aceptación: cinco hechos exactos desde dominio real; campos persistidos correctos; precio/presentación posteriores no cambian coste anterior; flags de riesgo idempotentes; fechas nulas antiguas preservadas; rechazo directo no muta stock; permisos país conservados; vacío200/0/0/0; regresión sin fallos/skips.

## Continuación: medir cobertura y revisar seguridad

Añadir conciliación interna de sólo lectura para entradas/salidas/cruces en una
ventana UTC y un país. Criterios: detectar capturas perdidas, duplicados, diferencias
de snapshots, receipt desconocido y campos legacy incompletos; rechazar entorno o
periodo inválido; no afirmar completitud de fuentes sin denominador independiente.
Verificar con PostgreSQL real en ambos países y HTTP/SQL aislado. Sin cambio público
de API, nuevo almacenamiento, reparación automática ni pipeline.

Contrastar el aviso de Next con advisories públicos, preparar el parche en copia
temporal y validar auditoría/pruebas/tipos/build. Aplicar dependencias al repositorio
requiere autorización expresa conforme a AGENTS; la propuesta se entrega revisable.
