# Kubernetes Capacity Forecasting & Scenario Modelling

A reconstructed portfolio project demonstrating Kubernetes workload monitoring, resource forecasting, traffic-growth what-if analysis, node sizing, and capacity reporting with Prometheus, Grafana, and Python.

> This is a new, reproducible starter implementation—not recovered original source code. The included sample values and model outputs are illustrative. Run the project and replace example metrics/results with measured data before presenting numerical claims in a CV or interview.

## Project goals
- Run a multi-node, on-prem-style Kubernetes lab using kind.
- Deploy sample services and collect CPU, memory, pod, and node metrics.
- Query historical time-series data from Prometheus.
- Forecast CPU and memory demand using pandas + scikit-learn linear regression.
- Model traffic growth and new-service rollout scenarios.
- Estimate worker-node count using configurable allocatable capacity and target utilization.
- Provide Grafana dashboard JSON and a weekly capacity report template.

## Architecture
```mermaid
flowchart TD
  A[Kind multi-node cluster] --> B[Sample services: web, API, worker]
  B --> C[Prometheus metrics]
  C --> D[Prometheus time-series store]
  D --> E[Python forecast and scenario model]
  D --> F[Grafana dashboards]
  E --> G[Capacity report: forecast, node count, headroom]
```

## Lab topology
The included kind config creates **1 control-plane + 2 worker nodes**. The manifests deploy **3 sample workloads** (`web`, `api`, `worker`) in namespace `capacity-lab`. These are lab settings, not prior measured project facts.

## Prerequisites
- Docker Desktop / Docker Engine
- `kind`, `kubectl`, Helm
- Python 3.10+
- Prometheus and Grafana installed through the `kube-prometheus-stack` Helm chart

## Quick start (Windows PowerShell)

### 1. Create the cluster
```powershell
kind create cluster --name capacity-lab --config k8s/kind-cluster.yaml
kubectl cluster-info --context kind-capacity-lab
kubectl get nodes -o wide
```

### 2. Deploy sample services
```powershell
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/sample-services.yaml
kubectl -n capacity-lab get pods
kubectl -n capacity-lab get svc
```

### 3. Install Prometheus and Grafana
```powershell
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
helm install monitoring prometheus-community/kube-prometheus-stack `
  --namespace monitoring --create-namespace `
  --values monitoring/values.yaml
```
Check:
```powershell
kubectl -n monitoring get pods
```

### 4. Access Grafana
```powershell
kubectl -n monitoring port-forward svc/monitoring-grafana 3000:80
```
Open `http://localhost:3000`. The chart's default admin username is `admin`; retrieve the generated password:
```powershell
kubectl -n monitoring get secret monitoring-grafana `
  -o jsonpath="{.data.admin-password}" | ForEach-Object { [System.Text.Encoding]::UTF8.GetString([System.Convert]::FromBase64String($_)) }
```
Import `grafana/capacity-dashboard.json` from Grafana's Dashboards → Import. Prometheus datasource is typically provisioned by the chart; select it if prompted.

### 5. Access Prometheus
```powershell
kubectl -n monitoring port-forward svc/monitoring-kube-prometheus-prometheus 9090:9090
```
Open `http://localhost:9090`.

### 6. Generate sample workload and capture metrics
```powershell
kubectl apply -f k8s/load-generator.yaml
kubectl -n capacity-lab get pods
```
Wait several minutes for Prometheus to collect data. The load generator is a basic demo; adjust replicas and workload settings for experiments.

### 7. Configure Python tools
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```
Set `PROMETHEUS_URL` in `.env` if it differs from `http://localhost:9090`. Keep Prometheus port-forward running while scripts execute.

### 8. Forecast and scenario modelling
```powershell
python forecasting/forecast_capacity.py --metric cpu --hours 24
python forecasting/forecast_capacity.py --metric memory --hours 24
python forecasting/scenario_model.py --traffic-growth 30 --new-service-cpu 0.25 --new-service-memory 256
python reporting/generate_weekly_report.py
```
Forecasting needs enough historical samples. With a short lab history, results are a demonstration, not a validated production forecast.

## Prometheus queries used
- CPU usage by namespace: `sum(rate(container_cpu_usage_seconds_total{namespace="capacity-lab",container!=""}[5m]))`
- Memory working set by namespace: `sum(container_memory_working_set_bytes{namespace="capacity-lab",container!=""})`
- Pod count: `count(kube_pod_info{namespace="capacity-lab"})`
- Node CPU capacity: `sum(kube_node_status_capacity{resource="cpu",unit="core"})`
- Node memory capacity: `sum(kube_node_status_capacity{resource="memory",unit="byte"})`

## Forecasting approach
The script fetches a Prometheus range query, aggregates values into a time series, and fits a simple linear trend using scikit-learn. It forecasts the selected horizon and reports MAE/MAPE on a chronological holdout where sufficient points exist. Linear regression is a baseline: it may perform poorly with seasonality, sudden changes, or sparse lab data.

## Scenario sizing
Scenario modelling estimates peak CPU and memory after:
- a percentage increase in existing traffic/demand
- an additional service with configurable CPU and memory demand

It calculates the required worker count using configurable per-worker capacity and a target utilization/headroom factor. This is a planning estimate—not a Kubernetes autoscaler or a guarantee of placement feasibility. Real sizing should also account for pod requests/limits, system reservations, topology, and workload constraints.

## Results
Use `reporting/weekly-capacity-report-template.md` and populate it with your actual run dates, query ranges, forecast error, observed usage, scenario assumptions, and node recommendation. Do not claim a specific forecast error until the model has been run against real historical metrics.

## Cleanup
```powershell
kind delete cluster --name capacity-lab
```

## Portfolio summary
Kubernetes capacity monitoring and forecasting lab using kind, Prometheus, Grafana, and Python. Collects CPU and memory telemetry, models future demand with a baseline regression forecast, and estimates node requirements under traffic-growth and service-rollout scenarios.
