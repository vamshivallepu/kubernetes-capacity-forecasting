# Metrics and Forecast Model

## Prometheus metrics
- CPU: rate of `container_cpu_usage_seconds_total` over a 5-minute window, aggregated by namespace.
- Memory: `container_memory_working_set_bytes`, aggregated by namespace.
- Cluster capacity: `kube_node_status_capacity` for CPU and memory.
- Pod count: `kube_pod_info`.

## Baseline forecasting
Python pulls a range query from Prometheus, converts timestamp/value points to pandas, and trains scikit-learn linear regression on time elapsed. A chronological final 20% holdout estimates MAE and MAPE. Forecasts are clipped at zero.

## Caveats
Linear trend models are baselines, not production-grade capacity predictors. They can miss daily/weekly seasonality, traffic spikes, deployments, and nonlinear saturation. Forecast error should only be reported after collecting representative data and evaluating on a holdout window.
