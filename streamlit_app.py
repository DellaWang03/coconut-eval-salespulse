from pathlib import Path

import streamlit as st

from salespulse.metrics import load_campaigns, monthly_summary


DATA_PATH = Path(__file__).parent / "data" / "campaigns.csv"


st.set_page_config(page_title="SalesPulse", layout="wide")
st.title("SalesPulse")

campaigns = load_campaigns(DATA_PATH)
summary = monthly_summary(campaigns)
latest = summary.iloc[-1]

col1, col2, col3 = st.columns(3)
col1.metric("Sales", f"${latest['sales']:,.0f}")
col2.metric("Uplift", f"${latest['uplift']:,.0f}")
col3.metric("Spend", f"${latest['spend']:,.0f}")

st.subheader("Monthly performance")
st.line_chart(summary.set_index("month")[["sales", "baseline_sales"]])
st.dataframe(summary, use_container_width=True)
