# Telemetry Data Pipeline · Phase 2

## Business Problem

High-volume device telemetry arrives with malformed payloads and retries, and valid events need to keep flowing when either occurs. Operations teams need p95 latency by device type to see where slow responses put service-level agreements at risk.

## Architecture Diagram

```mermaid
flowchart TD
    JSON["Telemetry JSON"] --> Loader["Python batch loader"]
    Loader --> Sessions["public.dim_sessions"]
    Loader --> Events["public.fact_telemetry"]
    Loader --> Quarantine["public.quarantine_telemetry"]
    Sessions --> StgSessions["analytics.stg_sessions"]
    Events --> StgTelemetry["analytics.stg_telemetry"]
    StgSessions --> Mart["analytics.mart_device_performance"]
    StgTelemetry --> Mart
    StgSessions --> Tests["17 dbt data quality tests"]
    StgTelemetry --> Tests
    Mart --> Tests
```

## Key Engineering Decisions

- **Non-blocking quarantine.** The loader writes invalid events to `public.quarantine_telemetry` with the raw event payload in the JSONB column `row_payload` and the rejection reason in `error_reason`. Valid records continue through ingestion.
- **Idempotent replay.** The loader keeps the first occurrence of each event ID in a batch. PostgreSQL uses `ON CONFLICT DO NOTHING` on session and event IDs. Quarantine uses the same conflict handling with a unique index on the event ID extracted from `row_payload` and `error_reason`.
- **Batch ingestion.** Python uses `psycopg2.extras.execute_values` to insert sessions, accepted events, and quarantined events in batches within one PostgreSQL transaction.
- **Layered analytics.** dbt staging views standardize field names and selected types while preserving source timestamps. The device mart reports event counts, active sessions, average CPU, peak memory, p95 latency, and latency rank. dbt tests cover keys, relationships, required fields, and metric ranges.
- **Reproducible execution.** `compose.yaml` starts PostgreSQL, generates and saves the input batch, runs the loader, and executes `dbt build`. A second run reuses the saved batch to verify replay behavior.

## Benchmarks & Verification Proof

These results come from the initial Docker Compose run and its replay against the same saved batch.

| Check | Verified result |
| --- | ---: |
| Base events generated | 50,000 |
| Sessions loaded | 1,000 |
| Clean events loaded | 48,951 |
| Invalid events quarantined | 1,049 |
| Extra duplicate input rows filtered | 1,028 |
| New rows on replay across sessions, telemetry, and quarantine | 0 |
| dbt data quality tests passed | 17/17 |

The live dbt build created a mart with five device types. This query checks that the mart accounts for all clean events.

```sql
SELECT count(*) AS device_types, sum(event_count) AS clean_events
FROM analytics.mart_device_performance;
```

For the verified Compose batch, the query should return:

```text
 device_types | clean_events
--------------+--------------
            5 |        48951
(1 row)
```

## Tech Stack

- **Database:** PostgreSQL 16
- **Ingestion:** Python and `psycopg2`
- **Transformation and testing:** dbt Core with `dbt-postgres`
- **Orchestration:** Docker Compose
- **Data model:** Star schema with the `dim_sessions` dimension and the `fact_telemetry` fact table

## Run the full pipeline with Docker Compose

Use the existing `.env` file, or copy `.env.example` to `.env` and set a local password. Docker Compose creates its own PostgreSQL instance and batch volume. The PostgreSQL service is reachable from the pipeline through the internal Compose network, so it can run alongside a separate local PostgreSQL instance.

```powershell
docker compose config --quiet
docker compose run --build --rm pipeline
docker compose run --rm pipeline
```

The first run creates a 50,000-base-event batch and runs `dbt build` after ingestion. The second reuses the same batch. It should insert zero new sessions, telemetry rows, and quarantine entries, then rebuild and test the analytics models.

The results are in `analytics.mart_device_performance`. Use `docker compose exec postgres sh` and then run:

```sh
psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c 'SELECT * FROM analytics.mart_device_performance ORDER BY latency_rank;'
```

## Run against an existing PostgreSQL instance

On a fresh database, apply `sql/001_ingestion.sql` first. Set `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, and `DB_PASSWORD` in the project’s `.env`. The same settings can be passed through the process environment, which takes precedence for Compose.

```powershell
py -3.12 -m venv .venv-dbt
.\.venv-dbt\Scripts\python.exe -m pip install -r requirements.txt
.\.venv-dbt\Scripts\python.exe run_dbt.py debug
.\.venv-dbt\Scripts\python.exe load_data.py
.\.venv-dbt\Scripts\python.exe run_dbt.py build
```

Run `py generate_logs.py` first if you need a batch. The loader creates the quarantine table and index if needed. If an existing quarantine table already contains duplicate event-and-reason pairs, review and resolve those records before creating the index.

## Ad-Hoc CLI Summary Report (`report_data.py`)

After loading a batch, run `py report_data.py` from the project folder. The report reads PostgreSQL using the existing `.env` settings and prints overall, per-device, and daily metrics. Each summary includes event count, distinct sessions with events, average CPU and memory usage, and average and peak latency.

Daily summaries use `recorded_at`. PostgreSQL timestamps that include a time zone are grouped in UTC. Timestamps stored without a time zone are grouped by their recorded date.

The overall summary from a separate local PostgreSQL run was:

```text
Overall telemetry
Events | Active sessions | Avg CPU % | Avg memory % | Avg latency ms | Peak latency ms
49,026 | 1,005           | 52.37     | 54.15        | 610.89         | 1200
```
