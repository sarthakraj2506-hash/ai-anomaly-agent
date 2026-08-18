from __future__ import annotations

from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = [
    "date",
    "traffic",
    "orders",
    "conversion_rate",
    "aov",
    "revenue",
    "marketing_cost",
    "refunds",
]


def load_business_excel(path: str | Path) -> pd.DataFrame:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Excel file not found: {path}")

    df = pd.read_excel(path)
    df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"]).sort_values("date").reset_index(drop=True)

    numeric_cols = [c for c in df.columns if c != "date"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Fill short gaps with forward/backward fill so monitoring does not crash
    df[numeric_cols] = df[numeric_cols].ffill().bfill()

    if "cac" not in df.columns:
        df["cac"] = df["marketing_cost"] / df["orders"].replace(0, pd.NA)
    if "roas" not in df.columns:
        df["roas"] = df["revenue"] / df["marketing_cost"].replace(0, pd.NA)
    if "refund_rate" not in df.columns:
        df["refund_rate"] = df["refunds"] / df["revenue"].replace(0, pd.NA)

    df["cac"] = df["cac"].astype(float).round(2)
    df["roas"] = df["roas"].astype(float).round(2)
    df["refund_rate"] = df["refund_rate"].astype(float).round(4)
    return df
