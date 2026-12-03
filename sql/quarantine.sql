CREATE TABLE IF NOT EXISTS public.quarantine_telemetry (
    quarantine_id serial PRIMARY KEY,
    row_payload jsonb NOT NULL,
    error_reason text NOT NULL,
    quarantined_at timestamp DEFAULT CURRENT_TIMESTAMP
);

CREATE UNIQUE INDEX IF NOT EXISTS quarantine_telemetry_event_reason_uq
    ON public.quarantine_telemetry ((row_payload ->> 'event_id'), error_reason);
