# Local Telemetry Data PipeLine (Phase 1)
An idempotent Python-to-PostgreSQL ingestion pipeline that generates mock device telemetry logs and loads them into a containerized Star Schema database.

## Tech Stack
- **Database:** PostgreSQL (Docker)
- **Ingestion:** Python, `psycopg2`
- **Schema:** Star Schema (`dim_sessions`, `fact_telemetry`)

## How To Run
1. Start the PostgreSQL container and create `dim_sessions` and `fact_telemetry`.
2. Generate mock telemetry logs:
   ```bash
   py generate_logs.py