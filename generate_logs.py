import random
import json
import uuid
from datetime import datetime
#generates logs
sessions =[]
devices =["laptop","desktop","mobile"]
for i in range (1,6):
    session={
        "session_id": 1000 + i,
        "user_id":f"user_{i}",
        "device_type": random.choice(devices),
        "started_at":datetime.now().isoformat()
    }
    sessions.append(session)
# generates 20 Telemetry events
events=[]
session_ids =[s["session_id"]for s in sessions]

for _ in range(20):
    event={
        "event_id":str(uuid.uuid4()),
        "session_id":random.choice(session_ids),
        "recorded_at":datetime.now().isoformat(),
        "cpu_usage":round(random.uniform(5.0,99.9),2),
        "memory_usage":round(random.uniform(10.0,95.0),2),
        "latency_ms":random.randint(10,500)
    }
    events.append(event)
print(events[:2])

output ={
    "sessions":sessions,
    "events":events

}
with  open("telemetry_logs.json", "w") as f:
    json.dump(output,f,indent=2)
print("Generated telemetry_logs.json sucessfully!")