from contextlib import closing

from database import connect_database

METRIC_COLUMNS = """
    COUNT(*) AS events,
    COUNT(DISTINCT event.session_id) AS active_sessions,
    AVG(event.cpu_usage) AS avg_cpu,
    AVG(event.memory_usage) AS avg_memory,
    AVG(event.latency_ms) AS avg_latency,
    MAX(event.latency_ms) AS peak_latency
"""
METRIC_LABELS = (
    "Events", "Active sessions", "Avg CPU %", "Avg memory %", "Avg latency ms", "Peak latency ms"
)
REPORTS = (
    (
        "Overall telemetry",
        METRIC_LABELS,
        f"""
        SELECT {METRIC_COLUMNS}
        FROM fact_telemetry AS event
        """,
    ),
    (
        "Telemetry by device type",
        ("Device type", *METRIC_LABELS),
        f"""
        SELECT device_session.device_type, {METRIC_COLUMNS}
        FROM fact_telemetry AS event
        JOIN dim_sessions AS device_session ON device_session.session_id = event.session_id
        GROUP BY device_session.device_type
        ORDER BY device_session.device_type
        """,
    ),
    (
        "Daily telemetry (UTC for timezone-aware timestamps)",
        ("Date", *METRIC_LABELS),
        f"""
        SELECT DATE(event.recorded_at) AS event_date, {METRIC_COLUMNS}
        FROM fact_telemetry AS event
        GROUP BY DATE(event.recorded_at)
        ORDER BY event_date
        """,
    ),
)


def print_report(title, labels, rows):
    print(f"\n{title}")
    print(" | ".join(labels))
    if not rows:
        print("No events.")
    for row in rows:
        *group, events, sessions, cpu, memory, latency, peak = row
        averages = ("N/A" if value is None else f"{value:.2f}" for value in (cpu, memory, latency))
        cells = (
            *map(str, group),
            f"{events:,}",
            f"{sessions:,}",
            *averages,
            "N/A" if peak is None else str(peak),
        )
        print(" | ".join(cells))


def report_data():
    with closing(connect_database()) as connection:
        connection.set_session(isolation_level="REPEATABLE READ", readonly=True)
        with connection, connection.cursor() as cursor:
            cursor.execute("SET LOCAL TIME ZONE 'UTC'")
            reports = []
            for title, labels, query in REPORTS:
                cursor.execute(query)
                reports.append((title, labels, cursor.fetchall()))

    for title, labels, rows in reports:
        print_report(title, labels, rows)


if __name__ == "__main__":
    report_data()
