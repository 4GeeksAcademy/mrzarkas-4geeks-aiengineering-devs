"""Explicit contract1.3.0 projection: no user/session identity or arbitrary JSON."""
import json
from datetime import UTC, datetime
from decimal import Decimal

from pydantic import BaseModel

from app.telemetry.schemas import VERSION

EVENT_TAG_FIELDS = {
    'inbound_order_completed': ('jurisdiction', 'environment', 'operationId', 'movementId', 'itemId'),
    'outbound_order_completed': ('jurisdiction', 'environment', 'operationId', 'movementId', 'itemId'),
    'inventory_validation_failed': ('jurisdiction', 'environment', 'operationId', 'reasonCode'),
    'stock_direct_update_rejected': ('jurisdiction', 'environment', 'operationId', 'channel'),
    'inventory_threshold_activated': ('jurisdiction', 'environment', 'itemId', 'scopeId', 'episodeId'),
    'inventory_viewed': ('jurisdiction', 'environment', 'view'),
    'product_selected': ('jurisdiction', 'environment', 'flowId'),
    'order_started': ('jurisdiction', 'environment', 'flowId', 'direction'),
    'order_abandoned': ('jurisdiction', 'environment', 'flowId', 'lastStep', 'durationMs'),
    'inventory_adjustment_completed': ('jurisdiction', 'environment', 'movementId', 'operationId'),
    'inventory_threshold_cleared': ('jurisdiction', 'environment', 'episodeId', 'itemId', 'scopeId'),
    'inventory_reconciliation_failed': ('jurisdiction', 'environment', 'checkId', 'check'),
    'authentication_failed': ('jurisdiction', 'environment', 'reasonCode'),
    'authentication_succeeded': ('jurisdiction', 'environment', 'channel'),
    'session_started': ('jurisdiction', 'environment', 'application'),
    'session_ended': ('jurisdiction', 'environment', 'reasonCode'),
    'authorization_denied': ('jurisdiction', 'environment', 'reasonCode', 'operation'),
    'navigation_viewed': ('jurisdiction', 'environment', 'view'),
    'frontend_timing_measured': ('jurisdiction', 'environment', 'metric', 'view'),
    'api_request_completed': ('jurisdiction', 'environment', 'route', 'statusCode', 'durationMs'),
    'application_error_observed': ('jurisdiction', 'environment', 'component', 'reasonCode'),
    'catalog_cache_observed': ('jurisdiction', 'environment', 'hits', 'misses', 'bypasses', 'windowSeconds'),
    'service_health_checked': ('jurisdiction', 'environment', 'check', 'outcome', 'durationMs'),
    'alert_triggered': ('jurisdiction', 'environment', 'episodeId', 'rule'),
    'notification_delivery_completed': ('jurisdiction', 'environment', 'notificationId', 'channel', 'outcome'),
    'job_run_completed': ('jurisdiction', 'environment', 'runId', 'job', 'outcome', 'durationMs'),
    'data_integrity_checked': ('jurisdiction', 'environment', 'check', 'outcome'),
    'incident_created': ('jurisdiction', 'environment', 'incidentId', 'auditId'),
    'incident_transitioned': ('jurisdiction', 'environment', 'incidentId', 'auditId'),
    'incident_assigned': ('jurisdiction', 'environment', 'incidentId', 'auditId'),
    'management_mutation_completed': ('jurisdiction', 'environment', 'auditId', 'resource', 'action'),
    'audit_accessed': ('jurisdiction', 'environment', 'surface'),
    'telemetry_contract_rejected': ('jurisdiction', 'environment', 'reasonCode', 'producer'),
    'telemetry_delivery_failed': ('jurisdiction', 'environment', 'producer', 'reasonCode'),
    'appointment_period_aggregated': ('jurisdiction', 'environment', 'aggregateId', 'periodStart', 'periodEnd', 'eligibleAppointments', 'noShows', 'attended', 'booked'),
    'billing_period_aggregated': ('jurisdiction', 'environment', 'aggregateId', 'periodStart', 'periodEnd', 'adjudicatedClaims', 'rejectedClaims', 'collectedMinor', 'dueMinor', 'currency', 'stream'),
    'experience_period_aggregated': ('jurisdiction', 'environment', 'aggregateId', 'periodStart', 'periodEnd', 'validResponses', 'satisfiedResponses'),
    'workforce_period_aggregated': ('jurisdiction', 'environment', 'aggregateId', 'periodStart', 'periodEnd', 'hiringDaysSum', 'filledRoles', 'departures', 'averageHeadcount', 'absenceHours', 'scheduledHours', 'expiredTraining', 'trainingEligible'),
    'clinical_workload_aggregated': ('jurisdiction', 'environment', 'aggregateId', 'periodStart', 'periodEnd', 'documentationMinutes', 'operatorDays'),
}

if VERSION != '1.3.0':
    raise RuntimeError('Telemetry mapping contract unavailable')


def map_event(event: BaseModel, *, include_request_id: bool = False) -> dict:
    from app.telemetry.supply_schemas import SupplyEvent
    if isinstance(event, SupplyEvent):
        tags = event.properties.model_dump(mode='json')
        tags.update(eventId=str(event.eventId), schemaVersion=event.schemaVersion)
        if len(json.dumps(tags, allow_nan=False, separators=(',', ':')).encode()) > 2048:
            raise ValueError('Invalid supply telemetry tags')
        return dict(timestamp=event.timestamp.astimezone(UTC), service='api', event_type=event.event_type,
                    level='warn' if event.event_type == 'direct_stock_edit_rejected' else 'info',
                    value=None, message=None, tags=tags)
    properties = event.properties.model_dump()
    tags = {key: properties[key] for key in EVENT_TAG_FIELDS[event.event_type]}
    tags.update(eventId=event.eventId, schemaVersion=event.schemaVersion)
    if include_request_id and event.requestId is not None:
        tags['requestId'] = event.requestId
    if any(value is not None and not isinstance(value, (str, int, float, bool)) for value in tags.values()):
        raise ValueError('Invalid telemetry tags')
    if len(json.dumps(tags, allow_nan=False, ensure_ascii=False, separators=(',', ':')).encode('utf-8')) > 2048:
        raise ValueError('Invalid telemetry tags')
    timestamp = datetime.fromisoformat(event.timestamp.replace('Z', '+00:00'))
    if timestamp.tzinfo is None:
        raise ValueError('Invalid telemetry timestamp')
    value = Decimal(str(properties['value'])) if event.event_type == 'frontend_timing_measured' else None
    return dict(timestamp=timestamp.astimezone(UTC), service='backoffice', event_type=event.event_type,
                level='info', value=value, message=None, tags=tags)
