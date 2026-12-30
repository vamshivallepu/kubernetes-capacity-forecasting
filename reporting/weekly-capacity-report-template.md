# Weekly Kubernetes Capacity Report

**Reporting period:** YYYY-MM-DD to YYYY-MM-DD  
**Cluster:** kind / lab / environment  
**Data source:** Prometheus  
**Prepared by:**  

## Executive summary
- Observed CPU and memory trend:
- Forecast horizon and peak estimate:
- Capacity risk / recommendation:
- Confidence and data limitations:

## Current utilisation
| Metric | Average | Peak | Available capacity | Target threshold |
|---|---:|---:|---:|---:|
| CPU (cores) | | | | |
| Memory (MiB/GiB) | | | | |

## Forecast evaluation
| Resource | Model | Horizon | Holdout MAE | Holdout MAPE | Notes |
|---|---|---|---:|---:|---|
| CPU | Linear regression | | | | |
| Memory | Linear regression | | | | |

## What-if scenarios
| Scenario | Traffic growth | Added service demand | Estimated worker count | Headroom |
|---|---:|---|---:|---|
| Baseline | 0% | None | | |
| Growth | +30% | None | | |
| Rollout | +30% | CPU: 0.25 core; memory: 256 MiB | | |

## Risks and recommendations
- Validate demand against workload requests and limits.
- Check node allocatable resources and system reservations.
- Review CPU throttling, pod pending events, and memory pressure.
- Repeat forecasts across representative weekly/peak traffic windows.

## Evidence
Attach Grafana dashboard screenshots, Prometheus query exports, forecast CSVs, and run configuration.

> Populate with measured data. Do not present example settings or unrun forecasts as benchmark results.
