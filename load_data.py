import json
import psycopg2
# Read JSON file
with open("telemetry_logs.json","r")as f:
    data= json.load(f)
print(f"Loaded {len(data['sessions'])} sessions and {len(data['events'])} events from JSON")

# Connect to PostgreSQL
# Write your username, password and database in following.
conn = psycopg2.connect(
    host="localhost",
    port="port",
    database="database_name",
    user="username",
    password="password"


)
cur =conn.cursor()
for s in data["sessions"]:
    cur.execute(
        """
        INSERT INTO dim_sessions (session_id, user_id, device_type, started_at)
        VAlUES (%s, %s, %s, %s)
        ON CONFLICT (session_id) DO NOTHING
        """,
        (s["session_id"],s["user_id"],s["device_type"],s["started_at"])
    )

for e in data ["events"]:
    cur.execute(
        """
        INSERT INTO fact_telemetry (event_id, session_id, recorded_at, cpu_usage, memory_usage, latency_ms)
        VALUES (%s, %s, %s, %s, %s ,%s)
        ON CONFLICT (event_id) DO NOTHING
        """,
        (e["event_id"],e["session_id"],e["recorded_at"],e["cpu_usage"],e["memory_usage"],e["latency_ms"])

    )

conn.commit()
cur.close()
conn.close()
print("Data loaded into PostgreSQL successfully!")
