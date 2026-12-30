import argparse
from datetime import datetime, timedelta, timezone
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from forecasting.prometheus_client import query_range

QUERIES = {
    "cpu": 'sum(rate(container_cpu_usage_seconds_total{namespace="capacity-lab",container!=""}[5m]))',
    "memory": 'sum(container_memory_working_set_bytes{namespace="capacity-lab",container!=""})',
}

def main():
    parser = argparse.ArgumentParser(description="Baseline linear trend forecast from Prometheus")
    parser.add_argument("--metric", choices=QUERIES, default="cpu")
    parser.add_argument("--hours", type=int, default=24)
    parser.add_argument("--lookback-hours", type=int, default=72)
    parser.add_argument("--step", default="60s")
    args = parser.parse_args()

    end = datetime.now(timezone.utc)
    start = end - timedelta(hours=args.lookback_hours)
    result = query_range(QUERIES[args.metric], start.isoformat(), end.isoformat(), args.step)
    if not result:
        raise SystemExit("Prometheus returned no series. Check monitoring, namespace, and port-forward.")
    points = result[0].get("values", [])
    if len(points) < 10:
        raise SystemExit(f"Only {len(points)} data points. Wait for more metrics or increase lookback.")

    df = pd.DataFrame(points, columns=["timestamp", "value"])
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="s", utc=True)
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.dropna().sort_values("timestamp")
    df["x_hours"] = (df["timestamp"] - df["timestamp"].min()).dt.total_seconds() / 3600
    values = df["value"].to_numpy()
    x = df[["x_hours"]].to_numpy()

    # Chronological holdout for a basic error estimate.
    split = max(5, int(len(df) * 0.8))
    split = min(split, len(df) - 2)
    model = LinearRegression().fit(x[:split], values[:split])
    holdout_pred = model.predict(x[split:])
    mae = float(np.mean(np.abs(values[split:] - holdout_pred)))
    denom = np.maximum(np.abs(values[split:]), 1e-8)
    mape = float(np.mean(np.abs(values[split:] - holdout_pred) / denom) * 100)

    final_x = float(df["x_hours"].iloc[-1])
    future_x = np.array([[final_x + h] for h in np.arange(1, args.hours + 1)])
    forecast = model.predict(future_x)
    forecast = np.maximum(forecast, 0)
    unit = "cores" if args.metric == "cpu" else "bytes"
    print(f"Metric: {args.metric} ({unit})")
    print(f"Data points: {len(df)} | Lookback: {args.lookback_hours} hours | Horizon: {args.hours} hours")
    print(f"Holdout MAE: {mae:.4f} {unit} | Holdout MAPE: {mape:.2f}%")
    print(f"Latest observed: {values[-1]:.4f} {unit}")
    print(f"Forecast peak over horizon: {forecast.max():.4f} {unit}")
    print("Forecast values (hour ahead, value):")
    for h, val in enumerate(forecast, start=1):
        print(f"{h},{val:.4f}")
    out = f"forecast_{args.metric}.csv"
    pd.DataFrame({"hours_ahead": range(1, len(forecast)+1), "forecast": forecast}).to_csv(out, index=False)
    print(f"Saved {out}")

if __name__ == "__main__":
    main()
