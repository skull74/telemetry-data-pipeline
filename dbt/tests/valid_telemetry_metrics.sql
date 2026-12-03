select *
from {{ ref('stg_telemetry') }}
where cpu_usage_pct not between 0 and 100
   or memory_usage_pct not between 0 and 100
   or latency_ms < 0
