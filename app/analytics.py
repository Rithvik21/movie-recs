import os, csv, time
from typing import Dict

LOG_DIR = os.path.join(os.getcwd(), "logs")
os.makedirs(LOG_DIR, exist_ok=True)
LOG_PATH = os.path.join(LOG_DIR, "analytics.csv")

def log_event(event: Dict):
    exists = os.path.exists(LOG_PATH)
    with open(LOG_PATH, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["ts","route","user_id","version","k","latency_ms","cache_hit","result_count"])
        if not exists:
            writer.writeheader()
        writer.writerow({
            "ts": int(time.time()*1000),
            "route": event.get("route",""),
            "user_id": event.get("user_id",""),
            "version": event.get("version",""),
            "k": event.get("k",""),
            "latency_ms": event.get("latency_ms",""),
            "cache_hit": event.get("cache_hit",""),
            "result_count": event.get("result_count","")
        })
