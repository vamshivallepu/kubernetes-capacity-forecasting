import argparse
import math
from forecasting.prometheus_client import query_instant

CPU_QUERY = 'sum(rate(container_cpu_usage_seconds_total{namespace="capacity-lab",container!=""}[5m]))'
MEM_QUERY = 'sum(container_memory_working_set_bytes{namespace="capacity-lab",container!=""})'

def current_value(query):
    rows = query_instant(query)
    return float(rows[0]["value"][1]) if rows else 0.0

def main():
    p = argparse.ArgumentParser(description="What-if demand and worker capacity estimate")
    p.add_argument("--traffic-growth", type=float, default=30, help="percent increase in current observed demand")
    p.add_argument("--new-service-cpu", type=float, default=0.25, help="additional service CPU demand in cores")
    p.add_argument("--new-service-memory", type=float, default=256, help="additional service memory demand in MiB")
    p.add_argument("--worker-cpu", type=float, default=2.0, help="assumed allocatable CPU cores per worker")
    p.add_argument("--worker-memory", type=float, default=2048, help="assumed allocatable memory MiB per worker")
    p.add_argument("--target-utilization", type=float, default=0.70, help="planning utilization target, e.g. 0.70")
    p.add_argument("--workers-current", type=int, default=2)
    a = p.parse_args()
    if not 0 < a.target_utilization <= 1:
        raise SystemExit("target utilization must be in (0,1]")

    cpu_now = current_value(CPU_QUERY)
    mem_now_mib = current_value(MEM_QUERY) / (1024**2)
    growth = 1 + a.traffic_growth / 100
    cpu_scenario = cpu_now * growth + a.new_service_cpu
    mem_scenario = mem_now_mib * growth + a.new_service_memory
    cpu_per_worker = a.worker_cpu * a.target_utilization
    mem_per_worker = a.worker_memory * a.target_utilization
    workers_cpu = math.ceil(cpu_scenario / cpu_per_worker) if cpu_per_worker else 0
    workers_mem = math.ceil(mem_scenario / mem_per_worker) if mem_per_worker else 0
    recommended = max(workers_cpu, workers_mem, 1)
    headroom_cpu = max(0, a.workers_current * cpu_per_worker - cpu_scenario)
    headroom_mem = max(0, a.workers_current * mem_per_worker - mem_scenario)

    print("=== Capacity What-if Scenario ===")
    print(f"Observed CPU demand: {cpu_now:.3f} cores")
    print(f"Observed memory demand: {mem_now_mib:.1f} MiB")
    print(f"Traffic growth: +{a.traffic_growth:.1f}%")
    print(f"Added service: {a.new_service_cpu:.2f} CPU cores, {a.new_service_memory:.1f} MiB")
    print(f"Scenario CPU demand: {cpu_scenario:.3f} cores")
    print(f"Scenario memory demand: {mem_scenario:.1f} MiB")
    print(f"Estimated workers by CPU: {workers_cpu}")
    print(f"Estimated workers by memory: {workers_mem}")
    print(f"Planning recommendation: {recommended} worker(s)")
    print(f"Current worker count: {a.workers_current}")
    print(f"CPU headroom at target: {headroom_cpu:.3f} cores")
    print(f"Memory headroom at target: {headroom_mem:.1f} MiB")
    print("Sizing is a simplified estimate; account for requests, system reservations, node constraints, and real allocatable capacity.")

if __name__ == "__main__":
    main()
