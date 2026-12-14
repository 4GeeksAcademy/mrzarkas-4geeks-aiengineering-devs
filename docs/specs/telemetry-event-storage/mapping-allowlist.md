# Allowlist de mapping — contrato 1.3.0

Estado: mapper implementado en services/central-api/app/telemetry/mapping.py y probado para los 39 tipos; sin nuevos productores. Derivada de `docs/telemetry/event-schemas.json`, contrastado con las dos copias de runtime idénticas. No cambia el catálogo ni habilita productores ausentes.

La siguiente lista es explícita por tipo. Validar primero con el modelo existente: properties extra/secretos/payloads/nesting ajenos al contrato rechazan individualmente el evento. Proyectar sólo estas claves del modelo validado; jamás aceptar el dict recibido por estar su clave en esta tabla. Los tipos/enums/patrones/rangos siguen siendo los publicados por el contrato 1.3.0. Valores null requeridos se conservan.

Metadata adicional de tags: eventId y schemaVersion para todos los eventos; requestId exclusivamente interno y no-null para correlación existente. No persistir sessionId/userId ni campos de autenticación. No añadir producer si el tipo no lo incluye. value sale de tags sólo en frontend_timing_measured y se mapea a NUMERIC; metric sigue en tags. Todas las demás magnitudes numéricas permanecen con su nombre y unidades contractuales en JSONB.

| event_type | Claves properties permitidas en tags | Proyección value |
|---|---|---|
| `inbound_order_completed` | `jurisdiction`, `environment`, `operationId`, `movementId`, `itemId` | NULL |
| `outbound_order_completed` | `jurisdiction`, `environment`, `operationId`, `movementId`, `itemId` | NULL |
| `inventory_validation_failed` | `jurisdiction`, `environment`, `operationId`, `reasonCode` | NULL |
| `stock_direct_update_rejected` | `jurisdiction`, `environment`, `operationId`, `channel` | NULL |
| `inventory_threshold_activated` | `jurisdiction`, `environment`, `itemId`, `scopeId`, `episodeId` | NULL |
| `inventory_viewed` | `jurisdiction`, `environment`, `view` | NULL |
| `product_selected` | `jurisdiction`, `environment`, `flowId` | NULL |
| `order_started` | `jurisdiction`, `environment`, `flowId`, `direction` | NULL |
| `order_abandoned` | `jurisdiction`, `environment`, `flowId`, `lastStep`, `durationMs` | NULL |
| `inventory_adjustment_completed` | `jurisdiction`, `environment`, `movementId`, `operationId` | NULL |
| `inventory_threshold_cleared` | `jurisdiction`, `environment`, `episodeId`, `itemId`, `scopeId` | NULL |
| `inventory_reconciliation_failed` | `jurisdiction`, `environment`, `checkId`, `check` | NULL |
| `authentication_failed` | `jurisdiction`, `environment`, `reasonCode` | NULL |
| `authentication_succeeded` | `jurisdiction`, `environment`, `channel` | NULL |
| `session_started` | `jurisdiction`, `environment`, `application` | NULL |
| `session_ended` | `jurisdiction`, `environment`, `reasonCode` | NULL |
| `authorization_denied` | `jurisdiction`, `environment`, `reasonCode`, `operation` | NULL |
| `navigation_viewed` | `jurisdiction`, `environment`, `view` | NULL |
| `frontend_timing_measured` | `jurisdiction`, `environment`, `metric`, `view` | properties.value |
| `api_request_completed` | `jurisdiction`, `environment`, `route`, `statusCode`, `durationMs` | NULL |
| `application_error_observed` | `jurisdiction`, `environment`, `component`, `reasonCode` | NULL |
| `catalog_cache_observed` | `jurisdiction`, `environment`, `hits`, `misses`, `bypasses`, `windowSeconds` | NULL |
| `service_health_checked` | `jurisdiction`, `environment`, `check`, `outcome`, `durationMs` | NULL |
| `alert_triggered` | `jurisdiction`, `environment`, `episodeId`, `rule` | NULL |
| `notification_delivery_completed` | `jurisdiction`, `environment`, `notificationId`, `channel`, `outcome` | NULL |
| `job_run_completed` | `jurisdiction`, `environment`, `runId`, `job`, `outcome`, `durationMs` | NULL |
| `data_integrity_checked` | `jurisdiction`, `environment`, `check`, `outcome` | NULL |
| `incident_created` | `jurisdiction`, `environment`, `incidentId`, `auditId` | NULL |
| `incident_transitioned` | `jurisdiction`, `environment`, `incidentId`, `auditId` | NULL |
| `incident_assigned` | `jurisdiction`, `environment`, `incidentId`, `auditId` | NULL |
| `management_mutation_completed` | `jurisdiction`, `environment`, `auditId`, `resource`, `action` | NULL |
| `audit_accessed` | `jurisdiction`, `environment`, `surface` | NULL |
| `telemetry_contract_rejected` | `jurisdiction`, `environment`, `reasonCode`, `producer` | NULL |
| `telemetry_delivery_failed` | `jurisdiction`, `environment`, `producer`, `reasonCode` | NULL |
| `appointment_period_aggregated` | `jurisdiction`, `environment`, `aggregateId`, `periodStart`, `periodEnd`, `eligibleAppointments`, `noShows`, `attended`, `booked` | NULL |
| `billing_period_aggregated` | `jurisdiction`, `environment`, `aggregateId`, `periodStart`, `periodEnd`, `adjudicatedClaims`, `rejectedClaims`, `collectedMinor`, `dueMinor`, `currency`, `stream` | NULL |
| `experience_period_aggregated` | `jurisdiction`, `environment`, `aggregateId`, `periodStart`, `periodEnd`, `validResponses`, `satisfiedResponses` | NULL |
| `workforce_period_aggregated` | `jurisdiction`, `environment`, `aggregateId`, `periodStart`, `periodEnd`, `hiringDaysSum`, `filledRoles`, `departures`, `averageHeadcount`, `absenceHours`, `scheduledHours`, `expiredTraining`, `trainingEligible` | NULL |
| `clinical_workload_aggregated` | `jurisdiction`, `environment`, `aggregateId`, `periodStart`, `periodEnd`, `documentationMinutes`, `operatorDays` | NULL |

No se permiten claves arbitrarias en el envelope ni en tags. Se excluyen contraseñas/tokens/cookies/Authorization/secretos/credenciales y texto personal porque no forman parte de ninguna allowlist publicada; no se crea una blacklist como sustitución de validar tipos y claves. Un valor con sintaxis permitida no demuestra anonimización universal: limitar datos a sintéticos y mantener revisión de privacidad pendiente.

TEST-006 compara cada una de las 39 proyecciones, preservación de dimensiones numéricas, constantes, metadata y offset UTC. TEST-014 cubre extras, nesting, tipos, tamaños/NaN, texto libre y no exposición en logs/DB. No deducir existencia de productores de la presencia de filas en esta tabla.
