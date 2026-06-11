from pathlib import Path

from salespulse.metrics import load_campaigns, monthly_summary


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
