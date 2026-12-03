import json
import logging
from collections import Counter
from contextlib import closing
from pathlib import Path

from psycopg2.extras import Json, execute_values

from database import connect_database

SESSION_INSERT = """
    INSERT INTO public.dim_sessions (session_id, user_id, device_type, started_at)
    VALUES %s
    ON CONFLICT (session_id) DO NOTHING
    RETURNING session_id
"""
EVENT_INSERT = """
    INSERT INTO public.fact_telemetry (
        event_id, session_id, recorded_at, cpu_usage, memory_usage, latency_ms
    )
    VALUES %s
    ON CONFLICT (event_id) DO NOTHING
    RETURNING event_id
"""
QUARANTINE_INSERT = """
    INSERT INTO public.quarantine_telemetry (row_payload, error_reason)
    VALUES %s
    ON CONFLICT ((row_payload ->> 'event_id'), error_reason) DO NOTHING
    RETURNING quarantine_id
"""


def clean_events(events, session_ids):
    seen_ids = set()
    accepted = []
    rejected = []
    duplicates = 0

    for event in events:
        event_id = event["event_id"]
        if event_id in seen_ids:
            duplicates += 1
            continue
        seen_ids.add(event_id)

        if event["session_id"] not in session_ids:
            rejected.append((event, "unknown session"))
        elif event["cpu_usage"] < 0:
            rejected.append((event, "negative CPU"))
        elif event["latency_ms"] is None:
            rejected.append((event, "missing latency"))
        else:
            accepted.append(event)

    return accepted, duplicates, rejected


def load_data():
    with open("telemetry_logs.json", encoding="utf-8") as source:
        data = json.load(source)

    sessions = data["sessions"]
    events = data["events"]
    session_ids = {session["session_id"] for session in sessions}
    accepted, duplicates, rejected = clean_events(events, session_ids)
    rejected_counts = Counter(reason for _, reason in rejected)
    logging.info(
        "Read %d sessions and %d event rows. Accepted %d, removed %d duplicates, "
        "and rejected %d (unknown session: %d, negative CPU: %d, missing latency: %d).",
        len(sessions),
        len(events),
        len(accepted),
        duplicates,
        len(rejected),
        rejected_counts["unknown session"],
        rejected_counts["negative CPU"],
        rejected_counts["missing latency"],
    )

    session_rows = [
        (row["session_id"], row["user_id"], row["device_type"], row["started_at"])
        for row in sessions
    ]
    event_rows = [
        (
            row["event_id"],
            row["session_id"],
            row["recorded_at"],
            row["cpu_usage"],
            row["memory_usage"],
            row["latency_ms"],
        )
        for row in accepted
    ]

    with closing(connect_database()) as connection:
        with connection, connection.cursor() as cursor:
            cursor.execute(
                Path(__file__).with_name("sql").joinpath("quarantine.sql").read_text(
                    encoding="utf-8"
                )
            )
            inserted_sessions = execute_values(
                cursor, SESSION_INSERT, session_rows, page_size=1_000, fetch=True
            )
            inserted_events = execute_values(
                cursor, EVENT_INSERT, event_rows, page_size=1_000, fetch=True
            )
            inserted_rejections = execute_values(
                cursor,
                QUARANTINE_INSERT,
                [(Json(event), reason) for event, reason in rejected],
                page_size=1_000,
                fetch=True,
            )

    logging.info(
        "Inserted %d sessions and %d events. Skipped %d existing sessions and %d existing events.",
        len(inserted_sessions),
        len(inserted_events),
        len(session_rows) - len(inserted_sessions),
        len(event_rows) - len(inserted_events),
    )
    logging.info(
        "Quarantined %d invalid events. Skipped %d existing quarantine entries.",
        len(inserted_rejections),
        len(rejected) - len(inserted_rejections),
    )


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
    )
    load_data()
