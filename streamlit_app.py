from pathlib import Path

import streamlit as st

from salespulse.metrics import (
    load_campaigns,
    filter_campaigns,
    kpi_summary,
    monthly_summary,
    channel_share,
    inefficient_campaigns,
)


DATA_PATH = Path(__file__).parent / "data" / "campaigns.csv"


st.set_page_config(page_title="SalesPulse", layout="wide")
st.title("SalesPulse")

campaigns = load_campaigns(DATA_PATH)

# Sidebar filters
st.sidebar.header("筛选条件")
all_regions = sorted(campaigns["region"].unique())
all_channels = sorted(campaigns["channel"].unique())
all_campaigns = sorted(campaigns["campaign"].unique())
sel_regions = st.sidebar.multiselect("Region", all_regions, default=all_regions)
sel_channels = st.sidebar.multiselect("Channel", all_channels, default=all_channels)
sel_campaigns = st.sidebar.multiselect("Campaign", all_campaigns, default=all_campaigns)

filtered = filter_campaigns(
    campaigns,
    regions=sel_regions,
    channels=sel_channels,
    campaigns=sel_campaigns,
)

# KPI metrics
kpi = kpi_summary(filtered)
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("销售额", f"${kpi['sales']:,.0f}")
c2.metric("订单数", f"{kpi['orders']:,}")
c3.metric("Uplift", f"${kpi['uplift']:,.0f}")
c4.metric("投放花费", f"${kpi['spend']:,.0f}")
c5.metric("ROI", f"{kpi['roi']:.2f}")

if filtered.empty:
    st.info("当前筛选条件下无数据，请调整筛选项。")
else:
    # Monthly sales comparison
    st.subheader("月度销售对比")
    summary = monthly_summary(filtered)
    st.line_chart(summary.set_index("month")[["sales", "baseline_sales"]])

    # Channel sales share
    st.subheader("渠道销售占比")
    ch_share = channel_share(filtered)
    st.bar_chart(ch_share.set_index("channel")["share"])

    # Inefficient campaigns table
    st.subheader("低效活动表")
    ineff = inefficient_campaigns(filtered)
    st.dataframe(ineff, use_container_width=True)
