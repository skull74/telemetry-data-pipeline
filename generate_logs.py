import json
import logging
import random
import time
import uuid
from datetime import datetime, timedelta

NUM_SESSIONS = 1_000
NUM_EVENTS = 50_000
DEVICE_TYPES = [
    "web",
    "mobile_ios",
    "mobile_android",
    "desktop_win",
    "iot_edge",
]


def generate_data():
    started = time.perf_counter()
    base_time = datetime.now() - timedelta(days=7)

    sessions = []
    for index in range(NUM_SESSIONS):
        session_start = base_time + timedelta(
            minutes=random.randint(0, 10_000)
        )
        sessions.append({
            "session_id": 2001 + index,
            "user_id": f"user_{random.randint(1, 400)}",
            "device_type": random.choice(DEVICE_TYPES),
            "started_at": session_start.isoformat(),
        })

    events = []
    dirty_count = 0
    duplicate_count = 0

    for _ in range(NUM_EVENTS):
        session = random.choice(sessions)
        session_start = datetime.fromisoformat(session["started_at"])
        event_time = session_start + timedelta(seconds=random.randint(1, 3600))

        event = {
            "event_id": str(uuid.uuid4()),
            "session_id": session["session_id"],
            "recorded_at": event_time.isoformat(),
            "cpu_usage": round(random.uniform(5.0, 99.5), 2),
            "memory_usage": round(random.uniform(10.0, 98.0), 2),
            "latency_ms": random.randint(15, 1200),
        }

        dirty_roll = random.random()
        if dirty_roll < 0.007:
            event["cpu_usage"] = -15.5
            dirty_count += 1
        elif dirty_roll < 0.014:
            event["latency_ms"] = None
            dirty_count += 1
        elif dirty_roll < 0.020:
            event["session_id"] = 999999
            dirty_count += 1

        events.append(event)

        if random.random() < 0.02:
            events.append(event.copy())
            duplicate_count += 1

    with open("telemetry_logs.json", "w", encoding="utf-8") as output_file:
        json.dump({"sessions": sessions, "events": events}, output_file)

    logging.info(
        "Generated %d sessions and %d event rows "
        "(%d dirty base events, %d extra duplicate rows) in %.2f seconds",
        len(sessions),
        len(events),
        dirty_count,
        duplicate_count,
        time.perf_counter() - started,
    )


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
    )
    generate_data()