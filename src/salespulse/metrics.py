from __future__ import annotations

from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = {
    "date",
    "store",
    "region",
    "channel",
    "campaign",
    "sales",
    "orders",
    "visits",
    "baseline_sales",
    "spend",
}


def load_campaigns(path: str | Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    missing = REQUIRED_COLUMNS.difference(frame.columns)
    if missing:
        raise ValueError(f"missing columns: {', '.join(sorted(missing))}")
    frame = frame.copy()
    frame["date"] = pd.to_datetime(frame["date"], errors="raise")
    for column in ["sales", "orders", "visits", "baseline_sales", "spend"]:
        frame[column] = pd.to_numeric(frame[column], errors="raise")
    frame["month"] = frame["date"].dt.to_period("M").astype(str)
    return frame


def monthly_summary(frame: pd.DataFrame) -> pd.DataFrame:
    grouped = (
        frame.groupby("month", as_index=False)
        .agg(
            sales=("sales", "sum"),
            baseline_sales=("baseline_sales", "sum"),
            spend=("spend", "sum"),
            orders=("orders", "sum"),
            visits=("visits", "sum"),
        )
        .sort_values("month")
        .reset_index(drop=True)
    )
    grouped["uplift"] = grouped["sales"] - grouped["baseline_sales"]
    grouped["conversion_rate"] = grouped["orders"] / grouped["visits"]
    return grouped
