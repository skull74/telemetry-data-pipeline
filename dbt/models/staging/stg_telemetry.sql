select
    cast(event_id as text) as event_id,
    cast(session_id as integer) as session_id,
    recorded_at as event_recorded_at,
    cast(cpu_usage as numeric) as cpu_usage_pct,
    cast(memory_usage as numeric) as memory_usage_pct,
    cast(latency_ms as integer) as latency_ms
from {{ source('telemetry', 'fact_telemetry') }}
