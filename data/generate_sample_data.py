"""
Generate a realistic daily business metrics Excel file with intentional anomalies
in the most recent week for portfolio demos.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent / "business_metrics.xlsx"


def main() -> None:
    rng = np.random.default_rng(42)
    dates = pd.date_range("2026-05-01", "2026-08-16", freq="D")
    n = len(dates)

    # Stable baseline with mild noise
    traffic = rng.normal(12000, 800, n).clip(8000, None)
    conversion = rng.normal(0.032, 0.0025, n).clip(0.015, 0.06)
    aov = rng.normal(48, 3, n).clip(30, None)
    cpc = rng.normal(0.85, 0.08, n).clip(0.4, None)
    refund_rate = rng.normal(0.028, 0.004, n).clip(0.005, 0.12)

    # Inject anomalies in the last 7 days:
    # - traffic / revenue spike (cheap traffic)
    # - conversion drop
    # - refunds up
    # - marketing cost up
    last7 = slice(-7, None)
    traffic[last7] = traffic[last7] * np.array([1.05, 1.12, 1.28, 1.45, 1.55, 1.48, 1.42])
    conversion[last7] = conversion[last7] * np.array([0.98, 0.92, 0.85, 0.72, 0.65, 0.68, 0.70])
    refund_rate[last7] = refund_rate[last7] * np.array([1.0, 1.05, 1.2, 1.45, 1.7, 1.65, 1.55])
    cpc[last7] = cpc[last7] * np.array([1.0, 1.05, 1.15, 1.3, 1.4, 1.35, 1.32])

    orders = (traffic * conversion).round().astype(int)
    revenue = orders * aov
    cost = traffic * cpc
    refunds = revenue * refund_rate

    df = pd.DataFrame(
        {
            "date": dates,
            "traffic": traffic.round(0).astype(int),
            "orders": orders,
            "conversion_rate": conversion.round(4),
            "aov": aov.round(2),
            "revenue": revenue.round(2),
            "marketing_cost": cost.round(2),
            "refunds": refunds.round(2),
            "refund_rate": refund_rate.round(4),
        }
    )
    # Derived KPIs managers care about
    df["cac"] = (df["marketing_cost"] / df["orders"]).round(2)
    df["roas"] = (df["revenue"] / df["marketing_cost"]).round(2)

    # A couple of missing values mid-period to exercise cleaning
    df.loc[20, "aov"] = np.nan
    df.loc[45, "marketing_cost"] = np.nan

    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_excel(OUT, index=False, sheet_name="daily_metrics")
    print(f"Wrote {OUT} ({len(df)} rows)")
    print("Injected anomalies in last 7 days: traffic/revenue up, conversion down, refunds/cost up.")


if __name__ == "__main__":
    main()
