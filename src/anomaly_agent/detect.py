from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np
import pandas as pd

# Higher is worse for these metrics when rising
HIGHER_IS_BAD = {"marketing_cost", "refunds", "refund_rate", "cac", "cpc"}
# Higher is better
HIGHER_IS_GOOD = {"revenue", "orders", "traffic", "conversion_rate", "aov", "roas"}

WATCH_METRICS = [
    "revenue",
    "orders",
    "traffic",
    "conversion_rate",
    "marketing_cost",
    "refunds",
    "refund_rate",
    "cac",
    "roas",
]


@dataclass
class Anomaly:
    metric: str
    latest_date: str
    latest_value: float
    baseline_mean: float
    pct_change_vs_baseline: float
    z_score: float
    direction: str  # up | down
    severity: str  # high | medium
    business_flag: str


def detect_anomalies(
    df: pd.DataFrame,
    *,
    baseline_window: int = 14,
    baseline_gap: int = 7,
    z_threshold: float = 2.0,
    pct_threshold: float = 0.20,
) -> list[Anomaly]:
    """
    Compare the latest day with a stable baseline window that ends `baseline_gap`
    days earlier. This avoids a bad recent week polluting the "normal" range.
    """
    need = baseline_window + baseline_gap + 1
    if len(df) < need:
        raise ValueError("Not enough rows for baseline window.")

    latest = df.iloc[-1]
    end = len(df) - 1 - baseline_gap
    start = end - baseline_window
    baseline = df.iloc[start:end]
    anomalies: list[Anomaly] = []

    for metric in WATCH_METRICS:
        if metric not in df.columns:
            continue
        series = baseline[metric].astype(float)
        mean = float(series.mean())
        std = float(series.std(ddof=0)) or 1e-9
        value = float(latest[metric])
        pct = (value - mean) / mean if mean != 0 else 0.0
        z = (value - mean) / std

        if abs(z) < z_threshold and abs(pct) < pct_threshold:
            continue

        direction = "up" if value > mean else "down"
        severity = "high" if abs(z) >= 3 or abs(pct) >= 0.35 else "medium"

        if metric in HIGHER_IS_BAD:
            business_flag = "concerning" if direction == "up" else "favorable"
        elif metric in HIGHER_IS_GOOD:
            business_flag = "favorable" if direction == "up" else "concerning"
        else:
            business_flag = "watch"

        # Only alert on concerning movements by default
        if business_flag != "concerning" and severity != "high":
            continue
        if business_flag != "concerning":
            continue

        anomalies.append(
            Anomaly(
                metric=metric,
                latest_date=pd.Timestamp(latest["date"]).strftime("%Y-%m-%d"),
                latest_value=round(value, 4),
                baseline_mean=round(mean, 4),
                pct_change_vs_baseline=round(pct * 100, 1),
                z_score=round(z, 2),
                direction=direction,
                severity=severity,
                business_flag=business_flag,
            )
        )

    anomalies.sort(key=lambda a: abs(a.z_score), reverse=True)
    return anomalies


def anomalies_to_frame(anomalies: list[Anomaly]) -> pd.DataFrame:
    if not anomalies:
        return pd.DataFrame(
            columns=[
                "metric",
                "latest_date",
                "latest_value",
                "baseline_mean",
                "pct_change_vs_baseline",
                "z_score",
                "direction",
                "severity",
                "business_flag",
            ]
        )
    return pd.DataFrame([asdict(a) for a in anomalies])
