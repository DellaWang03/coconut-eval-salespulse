from __future__ import annotations

from pathlib import Path
from typing import Sequence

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


def filter_campaigns(
    frame: pd.DataFrame,
    regions: Sequence[str] | None = None,
    channels: Sequence[str] | None = None,
    campaigns: Sequence[str] | None = None,
) -> pd.DataFrame:
    df = frame.copy()
    if regions is not None:
        df = df[df["region"].isin(regions)]
    if channels is not None:
        df = df[df["channel"].isin(channels)]
    if campaigns is not None:
        df = df[df["campaign"].isin(campaigns)]
    return df.reset_index(drop=True)


def kpi_summary(frame: pd.DataFrame) -> dict:
    sales = frame["sales"].sum()
    orders = frame["orders"].sum()
    uplift = (frame["sales"] - frame["baseline_sales"]).sum()
    spend = frame["spend"].sum()
    roi = uplift / spend if spend != 0 else 0.0
    return {
        "sales": sales,
        "orders": int(orders),
        "uplift": uplift,
        "spend": spend,
        "roi": roi,
    }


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


def channel_share(frame: pd.DataFrame) -> pd.DataFrame:
    grouped = (
        frame.groupby("channel", as_index=False)
        .agg(sales=("sales", "sum"))
    )
    total = grouped["sales"].sum()
    grouped["share"] = grouped["sales"] / total if total != 0 else 0.0
    return grouped.sort_values("sales", ascending=False).reset_index(drop=True)


def inefficient_campaigns(frame: pd.DataFrame) -> pd.DataFrame:
    grouped = (
        frame.groupby("campaign", as_index=False)
        .agg(
            sales=("sales", "sum"),
            baseline_sales=("baseline_sales", "sum"),
            spend=("spend", "sum"),
            orders=("orders", "sum"),
            visits=("visits", "sum"),
        )
    )
    grouped["uplift"] = grouped["sales"] - grouped["baseline_sales"]
    grouped["roi"] = grouped.apply(
        lambda r: r["uplift"] / r["spend"] if r["spend"] != 0 else 0.0, axis=1
    )
    grouped["conversion_rate"] = grouped["orders"] / grouped["visits"]

    def _reasons(row: pd.Series) -> str:
        parts = []
        if row["uplift"] < 0:
            parts.append("uplift<0")
        if row["roi"] < 0.8:
            parts.append("ROI<0.8")
        if row["conversion_rate"] < 0.14:
            parts.append("转化率<14%")
        return "; ".join(parts) if parts else ""

    grouped["reason"] = grouped.apply(_reasons, axis=1)
    grouped["_priority"] = (grouped["reason"] != "").astype(int)
    grouped = grouped.sort_values(
        ["_priority", "roi"], ascending=[False, True]
    ).reset_index(drop=True)
    grouped = grouped.drop(columns=["_priority"])
    return grouped
