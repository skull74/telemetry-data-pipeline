select
    cast(session_id as integer) as session_id,
    cast(user_id as text) as user_id,
    lower(trim(cast(device_type as text))) as device_type,
    started_at as session_started_at
from {{ source('telemetry', 'dim_sessions') }}
