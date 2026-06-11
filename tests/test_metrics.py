from pathlib import Path

import pandas as pd

from salespulse.metrics import (
    load_campaigns,
    filter_campaigns,
    kpi_summary,
    monthly_summary,
    channel_share,
    inefficient_campaigns,
)


DATA_PATH = Path(__file__).parents[1] / "data" / "campaigns.csv"


def test_load_campaigns_adds_month_and_parses_numeric_columns():
    frame = load_campaigns(DATA_PATH)

    assert len(frame) == 24
    assert frame.loc[0, "month"] == "2026-01"
    assert frame["sales"].sum() == 227600


def test_monthly_summary_orders_months_and_calculates_uplift():
    frame = load_campaigns(DATA_PATH)
    summary = monthly_summary(frame)

    assert summary["month"].tolist() == ["2026-01", "2026-02", "2026-03"]
    march = summary[summary["month"] == "2026-03"].iloc[0]
    assert march["sales"] == 78300
    assert march["uplift"] == 3800
    assert round(march["conversion_rate"], 4) == round(3158 / 19120, 4)


def test_filter_none_returns_all():
    frame = load_campaigns(DATA_PATH)
    result = filter_campaigns(frame)
    assert len(result) == 24


def test_filter_empty_regions_returns_empty():
    frame = load_campaigns(DATA_PATH)
    result = filter_campaigns(frame, regions=[])
    assert len(result) == 0


def test_filter_empty_channels_returns_empty():
    frame = load_campaigns(DATA_PATH)
    result = filter_campaigns(frame, channels=[])
    assert len(result) == 0


def test_filter_empty_campaigns_returns_empty():
    frame = load_campaigns(DATA_PATH)
    result = filter_campaigns(frame, campaigns=[])
    assert len(result) == 0


def test_filter_all_empty_returns_empty():
    frame = load_campaigns(DATA_PATH)
    result = filter_campaigns(frame, regions=[], channels=[], campaigns=[])
    assert len(result) == 0


def test_filter_combined():
    frame = load_campaigns(DATA_PATH)
    result = filter_campaigns(frame, regions=["North"], channels=["Email"])
    assert all(result["region"] == "North")
    assert all(result["channel"] == "Email")
    assert len(result) > 0


def test_kpi_roi_divide_by_zero():
    frame = pd.DataFrame(
        {
            "sales": [100],
            "orders": [10],
            "visits": [50],
            "baseline_sales": [80],
            "spend": [0],
        }
    )
    kpi = kpi_summary(frame)
    assert kpi["roi"] == 0.0
    assert kpi["uplift"] == 20


def test_inefficient_campaigns_sorting():
    frame = load_campaigns(DATA_PATH)
    ineff = inefficient_campaigns(frame)
    has_reason = ineff[ineff["reason"] != ""]
    no_reason = ineff[ineff["reason"] == ""]
    if not has_reason.empty and not no_reason.empty:
        assert has_reason.index.max() < no_reason.index.min()


def test_inefficient_campaigns_multi_reason():
    frame = pd.DataFrame(
        {
            "campaign": ["BadCamp", "BadCamp"],
            "sales": [50, 50],
            "baseline_sales": [200, 200],
            "spend": [500, 500],
            "orders": [5, 5],
            "visits": [100, 100],
        }
    )
    ineff = inefficient_campaigns(frame)
    row = ineff[ineff["campaign"] == "BadCamp"].iloc[0]
    assert "uplift<0" in row["reason"]
    assert "ROI<0.8" in row["reason"]
    assert "转化率<14%" in row["reason"]


def test_channel_share_sums_to_one():
    frame = load_campaigns(DATA_PATH)
    cs = channel_share(frame)
    assert abs(cs["share"].sum() - 1.0) < 1e-9
