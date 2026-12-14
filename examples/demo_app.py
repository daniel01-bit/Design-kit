"""Every designkit piece on one page. Run: streamlit run examples/demo_app.py

Use it as a visual reference and as a starting point for new dashboards.
Toggle the sidebar switches to see the empty, error and stale states.
"""

from datetime import datetime, timedelta, timezone

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

from designkit import charts, fmt, page, tables
from designkit.page import KPI, Status

page.setup("designkit demo")

with st.sidebar:
    st.subheader("Demo controls")
    show_empty = st.toggle("Show empty state")
    show_error = st.toggle("Show error state")
    stale = st.toggle("Pretend data is stale")


@st.cache_data(ttl=3600)
def load_prices(seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    days = pd.bdate_range(end=pd.Timestamp.today().normalize(), periods=90)
    rows = []
    for t, drift in [("SPY", 0.0004), ("AAPL", 0.0006), ("MSFT", 0.0005), ("NVDA", 0.0009)]:
        r = rng.normal(drift, 0.012, len(days))
        rows.append(pd.DataFrame({"date": days, "ticker": t, "value": 100 * np.cumprod(1 + r)}))
    return pd.concat(rows, ignore_index=True)


updated = datetime.now(timezone.utc) - (timedelta(days=3) if stale else timedelta(hours=2))

page.header(
    "Portfolio overview",
    subtitle="Paper portfolio vs SPY. Prices are end of day.",
    eyebrow="trading-sim",
    statuses=[page.freshness(updated), Status("Paper trading", "info")],
)

# Filters: one row, above what they filter
f1, f2, _ = st.columns([2, 2, 3])
period = f1.selectbox("Period", ["30 days", "60 days", "90 days"], index=2)
all_tickers = ["SPY", "AAPL", "MSFT", "NVDA"]          # the FULL stable list
picked = f2.multiselect("Tickers", all_tickers, default=all_tickers)

if show_error:
    page.error("Could not load prices", "Yahoo Finance did not respond.")
    st.stop()

with st.spinner("Loading prices…"):
    df = load_prices()

n_days = int(period.split()[0])
df = df[df["date"] >= df["date"].max() - pd.Timedelta(days=n_days)]
df = df[df["ticker"].isin(picked)]

if show_empty or df.empty:
    page.empty("No data for this selection", "Pick at least one ticker, or a longer period.")
    st.stop()

page.kpis([
    KPI("Portfolio value", fmt.money(1_284_530, "THB", digits=0), fmt.delta(0.0123), "today"),
    KPI("Return vs SPY", fmt.pct(0.021, signed=True), fmt.delta(0.004, kind="pp"), "30 days"),
    KPI("Max drawdown", fmt.pct(0.084), fmt.delta(-0.012, kind="pp", good_when="down"), "smaller is better"),
    KPI("Open positions", fmt.num(7), None, "of 10 allowed"),
])

page.section("NVDA led the period; the portfolio stayed close to SPY",
             "Value of 100 invested at the start of the period")
colors = charts.entity_colors(all_tickers, page.mode())   # built from the full list
line = alt.Chart(df).mark_line(strokeWidth=2).encode(
    x=alt.X("date:T", title=None),
    y=alt.Y("value:Q", title="Value (start = 100)", scale=alt.Scale(zero=False)),
    color=alt.Color("ticker:N", scale=charts.altair_scale(colors), title=None),
    tooltip=[alt.Tooltip("ticker:N"), alt.Tooltip("date:T"), alt.Tooltip("value:Q", format=",.1f")],
)
page.chart(line, "Yahoo Finance (demo data)", updated)

page.section("Positions", "Sorted by return")
pos = pd.DataFrame({
    "Ticker": ["NVDA", "AAPL", "MSFT", "AMD", "TSLA"],
    "Value (฿)": [312_400, 251_900, 240_100, 98_300, 61_200],
    "Weight": [0.243, 0.196, 0.187, 0.077, 0.048],
    "Return (5d)": [0.041, 0.012, -0.003, -0.027, None],
}).sort_values("Return (5d)", ascending=False)
st.dataframe(
    tables.styled(pos, pct=["Weight", "Return (5d)"], money=["Value (฿)"], signed=["Return (5d)"],
                  mode=page.mode()),
    hide_index=True,
)
page.source("Paper portfolio ledger", updated)

page.section("Badges and callouts")
page.badges([("Passed", "good"), ("Check", "warning"), ("Failed", "critical"),
             ("Beta", "info"), ("Draft", "neutral")])
page.callout("Backtest finished", "16 sources tested; 1 passed the Holm correction.", "good")
page.callout("Costs dominate short holds", "A 0.6% round trip is larger than any edge measured.", "warning")
