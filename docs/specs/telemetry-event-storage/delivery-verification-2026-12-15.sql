-- Read-only delivery evidence from the existing synthetic PostgreSQL database.
-- No new events are generated; these are actual stored rows, not fixtures.
BEGIN READ ONLY;
WITH business AS (
    SELECT timestamp,service,event_type,level,value,message,tags
    FROM public.telemetry_events
    WHERE event_type='incident_transitioned'
    ORDER BY timestamp DESC,id DESC LIMIT 1
), technical AS (
    SELECT timestamp,service,event_type,level,value,message,tags
    FROM public.telemetry_events
    WHERE event_type IN ('navigation_viewed','session_started','service_health_checked','api_request_completed')
    ORDER BY timestamp DESC,id DESC LIMIT 4
), selected AS (
    SELECT * FROM business UNION ALL SELECT * FROM technical
)
SELECT jsonb_build_object(
    'observed_at_utc', CURRENT_TIMESTAMP,
    'database_source', 'habitual synthetic development PostgreSQL; independent read-only connection',
    'columns', (SELECT jsonb_agg(to_jsonb(c) ORDER BY ordinal_position) FROM (
        SELECT column_name,data_type,is_nullable,column_default,ordinal_position
        FROM information_schema.columns WHERE table_schema='public' AND table_name='telemetry_events'
    ) c),
    'indexes', (SELECT jsonb_agg(to_jsonb(i) ORDER BY indexname) FROM (
        SELECT indexname,indexdef FROM pg_indexes WHERE schemaname='public' AND tablename='telemetry_events'
    ) i),
    'rows', (SELECT jsonb_agg(jsonb_build_object(
        'timestamp',timestamp,'service',service,'event_type',event_type,'level',level,
        'value',value,'message',message,
        'tags',tags - 'userId' - 'sessionId' - 'requestId'
    ) ORDER BY event_type,timestamp) FROM selected),
    'sample_policy', 'one existing incident_transitioned business row and four existing technical rows; user/session/request identity excluded from export',
    'mixed_batch_valid_event_ids_found', (SELECT count(*) FROM public.telemetry_events WHERE tags->>'eventId' IN (
        'acaea4a9-6c96-41d5-9ac4-51f7ccb003dd','bb491c19-d181-4758-8d49-7e0c9ba9850e',
        '69d86a8a-94c3-408f-b967-e51cf4621f2b','30e26358-6b9c-465a-b40a-c3c3c9239d60',
        'f85067f7-521b-4931-943c-b4c16909f991')),
    'runtime_owner_can_update',has_table_privilege(current_user,'public.telemetry_events','UPDATE'),
    'runtime_owner_can_delete',has_table_privilege(current_user,'public.telemetry_events','DELETE')
);
ROLLBACK;
