with device_metrics as (
    select
        sessions.device_type,
        count(*) as event_count,
        count(distinct events.session_id) as active_sessions,
        round(avg(events.cpu_usage_pct), 2) as avg_cpu_pct,
        max(events.memory_usage_pct) as peak_memory_pct,
        percentile_cont(0.95) within group (
            order by cast(events.latency_ms as double precision)
        ) as p95_latency_ms
    from {{ ref('stg_telemetry') }} as events
    inner join {{ ref('stg_sessions') }} as sessions using (session_id)
    group by sessions.device_type
)

select
    device_type,
    event_count,
    active_sessions,
    avg_cpu_pct,
    peak_memory_pct,
    p95_latency_ms,
    dense_rank() over (order by p95_latency_ms desc) as latency_rank
from device_metrics
