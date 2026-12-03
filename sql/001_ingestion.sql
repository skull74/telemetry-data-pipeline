CREATE TABLE IF NOT EXISTS public.dim_sessions (
    session_id integer PRIMARY KEY,
    user_id text NOT NULL,
    device_type text NOT NULL,
    started_at timestamp NOT NULL
);

CREATE TABLE IF NOT EXISTS public.fact_telemetry (
    event_id uuid PRIMARY KEY,
    session_id integer NOT NULL REFERENCES public.dim_sessions (session_id),
    recorded_at timestamp NOT NULL,
    cpu_usage numeric NOT NULL,
    memory_usage numeric NOT NULL,
    latency_ms integer NOT NULL
);
