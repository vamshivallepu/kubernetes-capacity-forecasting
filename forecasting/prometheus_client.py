import os
import requests
from dotenv import load_dotenv

load_dotenv()
PROM_URL = os.getenv("PROMETHEUS_URL", "http://localhost:9090").rstrip("/")

def query_range(query, start, end, step="60s"):
    response = requests.get(
        f"{PROM_URL}/api/v1/query_range",
        params={"query": query, "start": start, "end": end, "step": step},
        timeout=30,
    )
    response.raise_for_status()
    payload = response.json()
    if payload.get("status") != "success":
        raise RuntimeError(f"Prometheus query failed: {payload}")
    return payload["data"]["result"]

def query_instant(query):
    response = requests.get(f"{PROM_URL}/api/v1/query", params={"query": query}, timeout=30)
    response.raise_for_status()
    payload = response.json()
    if payload.get("status") != "success":
        raise RuntimeError(f"Prometheus query failed: {payload}")
    return payload["data"]["result"]
