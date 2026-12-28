-- Read-only academic evidence; execute on isolated synthetic QA only.
SELECT column_name,data_type,is_nullable,column_default
FROM information_schema.columns WHERE table_name='telemetry_events'
ORDER BY ordinal_position;
SELECT indexname,indexdef FROM pg_indexes WHERE tablename='telemetry_events';
SELECT id,timestamp,service,event_type,level,value,message,tags
FROM telemetry_events ORDER BY timestamp DESC LIMIT 5;
-- Use telemetry-rows.json for the captured five-row sample with both categories.
