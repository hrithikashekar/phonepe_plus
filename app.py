"""PhonePe Pulse Explorer: an interactive geo dashboard built on the PhonePe/pulse open data."""
from pathlib import Path
import json

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).parent
VIOLET, TEAL, AMBER, ROSE, SLATE = "#5f259f", "#00a99d", "#f4a259", "#e5446d", "#7b8497"
SEQ = ["#f1eafa", "#c9b0ea", "#9b63d6", "#5f259f", "#2b0f4d"]
CAT = [VIOLET, TEAL, AMBER, ROSE, SLATE, "#2d6cdf", "#2f4858"]

st.set_page_config(page_title="PhonePe Pulse Explorer", layout="wide")
import plotly.io as pio
pio.templates["pp"] = go.layout.Template(layout=dict(
    font=dict(family="Figtree, sans-serif", color="#1d1233", size=13), colorway=CAT,
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    title=dict(font=dict(size=16, color="#1d1233"), x=0.0, xanchor="left"),
    xaxis=dict(gridcolor="#eee8f6", zerolinecolor="#eee8f6", linecolor="#e3d8f2"),
    yaxis=dict(gridcolor="#eee8f6", zerolinecolor="#eee8f6"),
    hoverlabel=dict(font_family="Figtree", bgcolor="white"),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, bgcolor="rgba(0,0,0,0)", title_text=""),
))
pio.templates.default = "pp"

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Figtree:wght@400;600;700;800&display=swap');
    html, body, [class*="css"], .stMarkdown, button, input, label { font-family: 'Figtree', sans-serif; }
    .stApp { background: #f6f2fc; }
    header[data-testid="stHeader"] { background: transparent; }
    footer, #MainMenu { visibility: hidden; }
    .block-container { padding-top: 1.4rem; max-width: 1500px; }

    .hero { background: linear-gradient(120deg, #3b1170 0%, #5f259f 55%, #8b4fd8 100%); border-radius: 22px;
            padding: 28px 34px; color: #fff; margin-bottom: 20px; position: relative; overflow: hidden;
            box-shadow: 0 10px 30px rgba(95,37,159,.25); }
    .hero::after { content: ""; position: absolute; right: -70px; top: -80px; width: 280px; height: 280px;
                   border-radius: 50%; background: rgba(255,255,255,.08); }
    .hero::before { content: ""; position: absolute; right: 120px; bottom: -110px; width: 220px; height: 220px;
                    border-radius: 50%; background: rgba(255,255,255,.06); }
    .hero h1 { color: #fff; font-size: 2.1rem; font-weight: 800; margin: 0; letter-spacing: -0.02em; padding: 0; }
    .hero p { margin: 6px 0 0; opacity: .88; font-size: 1.02rem; }
    .chips { margin-top: 16px; display: flex; gap: 8px; flex-wrap: wrap; position: relative; z-index: 1; }
    .chip { background: rgba(255,255,255,.17); border: 1px solid rgba(255,255,255,.3); padding: 5px 14px;
            border-radius: 999px; font-size: .82rem; font-weight: 700; }

    [data-testid="stMetric"] { background: #fff; border-radius: 16px; padding: 16px 18px 14px;
            border-top: 4px solid #5f259f; box-shadow: 0 1px 2px rgba(60,20,110,.06), 0 8px 22px rgba(60,20,110,.06); }
    [data-testid="stMetricLabel"] p { font-weight: 700; color: #7a6c92; font-size: .82rem; text-transform: uppercase; letter-spacing: .03em; }
    [data-testid="stMetricValue"] { font-weight: 800; color: #1d1233; font-size: 1.5rem; }
    [data-testid="stMetricValue"] > div { white-space: normal; overflow: visible; text-overflow: clip; line-height: 1.2; }
    [data-testid="stMetric"] { min-height: 112px; }
    [data-testid="stToolbar"], [data-testid="stAppDeployButton"], .stDeployButton { display: none !important; }
    [data-testid="stPlotlyChart"] > div, [data-testid="stPlotlyChart"] .js-plotly-plot, [data-testid="stPlotlyChart"] .plotly,
    [data-testid="stPlotlyChart"] .main-svg { background: transparent !important; }

    [data-testid="stPlotlyChart"] { background: #fff; border-radius: 16px; padding: 0 8px; overflow: hidden;
            box-shadow: 0 1px 2px rgba(60,20,110,.06), 0 8px 22px rgba(60,20,110,.06); }

    .stTabs [data-baseweb="tab-list"] { gap: 10px; margin: 8px 0 12px; border-bottom: none; }
    .stTabs [data-testid="stTab"], .stTabs button[role="tab"] { background: #ffffff; border-radius: 999px; padding: 8px 22px; height: auto;
            border: 1px solid #e3d8f2; box-shadow: 0 1px 3px rgba(60,20,110,.08); }
    .stTabs [data-testid="stTab"] p, .stTabs [data-testid="stTab"] div { font-weight: 700; color: #5f259f; font-size: .95rem; }
    .stTabs [data-testid="stTab"][aria-selected="true"], .stTabs button[role="tab"][aria-selected="true"] { background: #5f259f; border-color: #5f259f; }
    .stTabs [data-testid="stTab"][aria-selected="true"] p, .stTabs [data-testid="stTab"][aria-selected="true"] div { color: #ffffff; }
    .stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none !important; }

    [data-testid="stSidebar"] { background: #ffffff; border-right: 1px solid #e3d8f2; }
    [data-testid="stSidebar"] .block-container, [data-testid="stSidebarUserContent"] { padding-top: 1rem; }
    .brand { display: flex; align-items: center; gap: 10px; margin-bottom: 4px; }
    .brand .logo { width: 38px; height: 38px; border-radius: 11px; background: linear-gradient(135deg,#5f259f,#8b4fd8);
                   color: #fff; font-weight: 800; display: flex; align-items: center; justify-content: center; font-size: 1.1rem; }
    .brand .name { font-weight: 800; font-size: 1.1rem; color: #1d1233; line-height: 1.1; }
    .brand .sub { font-size: .75rem; color: #7a6c92; }
    .grp { font-size: .7rem; font-weight: 800; letter-spacing: .1em; text-transform: uppercase; color: #8b4fd8;
           margin: 18px 0 0; padding-bottom: 4px; border-bottom: 1px solid #efe8f8; }

    .insight { background: #fff; border-left: 5px solid #00a99d; border-radius: 12px; padding: 12px 18px;
               margin: 16px 0 8px; box-shadow: 0 1px 2px rgba(60,20,110,.06), 0 6px 18px rgba(60,20,110,.05); font-size: .97rem; }
    .insight b { color: #5f259f; }
    h2, h3 { font-weight: 800; color: #1d1233; }
    .stDownloadButton button { border-radius: 999px; font-weight: 700; border: 1px solid #5f259f; color: #5f259f; }
    </style>
    """,
    unsafe_allow_html=True,
)

REGIONS = {
    "North": ["Delhi", "Haryana", "Himachal Pradesh", "Jammu and Kashmir", "Ladakh", "Punjab",
              "Uttarakhand", "Chandigarh", "Rajasthan", "Uttar Pradesh"],
    "Central": ["Chhattisgarh", "Madhya Pradesh"],
    "West": ["Goa", "Gujarat", "Maharashtra", "Dadra and Nagar Haveli and Daman and Diu"],
    "South": ["Andhra Pradesh", "Karnataka", "Kerala", "Tamil Nadu", "Telangana", "Puducherry"],
    "East": ["Bihar", "Jharkhand", "Odisha", "West Bengal"],
    "North-East": ["Arunachal Pradesh", "Assam", "Manipur", "Meghalaya", "Mizoram", "Nagaland",
                   "Sikkim", "Tripura"],
    "Islands": ["Andaman and Nicobar Islands", "Lakshadweep"],
}
STATE_REGION = {s: r for r, ss in REGIONS.items() for s in ss}


# ---------- formatting ----------
def inr(x):
    if x is None or pd.isna(x):
        return "n/a"
    if abs(x) >= 1e12:
        return f"₹{x / 1e12:,.2f} lakh Cr"
    if abs(x) >= 1e7:
        return f"₹{x / 1e7:,.1f} Cr"
    if abs(x) >= 1e5:
        return f"₹{x / 1e5:,.1f} lakh"
    return f"₹{x:,.0f}"


def num(x):
    if x is None or pd.isna(x):
        return "n/a"
    for div, suf in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
        if abs(x) >= div:
            return f"{x / div:,.2f}{suf}"
    return f"{x:,.0f}"


def ratio(x):
    return "n/a" if x is None or pd.isna(x) else f"{x:,.1f}"


METRICS = {
    "Transaction amount": ("Amount", inr),
    "Transaction count": ("Count", num),
    "Average ticket size": ("AvgTicket", inr),
    "Registered users": ("RegisteredUsers", num),
    "Registered merchants": ("RegisteredMerchants", num),
    "Transactions per user": ("TxnsPerUser", ratio),
    "Amount per user": ("AmountPerUser", inr),
}


# ---------- data ----------
@st.cache_data
def load():
    d = ROOT / "data"
    rd = lambda f: pd.read_csv(d / f, parse_dates=["Period"])
    mt, mu, mm, at = rd("map_txn.csv"), rd("map_user.csv"), rd("map_merchant.csv"), rd("agg_txn.csv")
    key = ["State", "Year", "Quarter"]
    st_t = mt[mt.District.isna()].drop(columns="District")
    st_u = mu[mu.District.isna()][key + ["RegisteredUsers"]]
    sq = (st_t.merge(st_u, on=key, how="left")
              .merge(mm[mm.District.isna()][key + ["RegisteredMerchants"]], on=key, how="left")
              .rename(columns={"TxnAmount": "Amount", "TxnCount": "Count"}))
    sq["Region"] = sq.State.map(STATE_REGION).fillna("Other")
    dt = mt[mt.District.notna()].merge(
        mu[mu.District.notna()][key + ["District", "RegisteredUsers"]], on=key + ["District"], how="left"
    ).rename(columns={"TxnAmount": "Amount", "TxnCount": "Count"})
    at = at[at.State != "India (All)"].copy()
    at["Region"] = at.State.map(STATE_REGION).fillna("Other")
    geo = json.loads((ROOT / "india_states.geojson").read_text())
    return sq, dt, at, geo


sq_all, dt_all, at_all, GEO = load()
YEARS = sorted(sq_all.Year.unique())
FULL_YEARS = [y for y in YEARS if sq_all[sq_all.Year == y].Quarter.nunique() == 4]
LAST_FULL = FULL_YEARS[-1]


from functools import lru_cache


@lru_cache(maxsize=64)
def view_for(names):
    """Centre and zoom that fit the given states (names is a tuple)."""
    xs, ys = [], []

    def walk(c):
        if isinstance(c[0], (int, float)):
            xs.append(c[0]); ys.append(c[1])
        else:
            for k in c:
                walk(k)
    for f in GEO["features"]:
        if f["properties"]["State"] in names:
            walk(f["geometry"]["coordinates"])
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    zoom = min(np.log2(430 * 360 / (512 * max(y1 - y0, 0.5))), np.log2(560 * 360 / (512 * max(x1 - x0, 0.5))))
    return dict(lat=(y0 + y1) / 2, lon=(x0 + x1) / 2), float(min(max(zoom, 3.0), 7.5))


def add_ratios(df):
    df = df.copy()
    df["AvgTicket"] = df.Amount / df.Count
    df["TxnsPerUser"] = df.Count / df.RegisteredUsers
    df["AmountPerUser"] = df.Amount / df.RegisteredUsers
    return df


def period_filter(df, year, quarter):
    m = pd.Series(True, index=df.index)
    if year != "All":
        m &= df.Year == year
    if quarter != "All":
        m &= df.Quarter == int(quarter[1])
    return df[m]


def by_state(df):
    """Flows are summed across the chosen periods; users and merchants use the latest period (they are cumulative)."""
    flows = df.groupby("State", as_index=False).agg(Amount=("Amount", "sum"), Count=("Count", "sum"))
    last = df.sort_values("Period").groupby("State").tail(1)[["State", "RegisteredUsers", "RegisteredMerchants"]]
    out = flows.merge(last, on="State")
    out["Region"] = out.State.map(STATE_REGION)
    return add_ratios(out)


def trend(df):
    g = df.groupby("Period", as_index=False).agg(
        Amount=("Amount", "sum"), Count=("Count", "sum"),
        RegisteredUsers=("RegisteredUsers", "sum"), RegisteredMerchants=("RegisteredMerchants", "sum"))
    return add_ratios(g)


def cagr(a, b, n):
    return (b / a) ** (1 / n) - 1 if a and a > 0 and b and b > 0 and n > 0 else np.nan


# ---------- sidebar: 12 dropdown filters ----------
sb = st.sidebar
sb.markdown('<div class="brand"><div class="logo">Pe</div><div><div class="name">Pulse Explorer</div>'
            '<div class="sub">12 filters</div></div></div>', unsafe_allow_html=True)
grp = lambda t: sb.markdown(f'<div class="grp">{t}</div>', unsafe_allow_html=True)
grp("Measure and period")
metric = sb.selectbox("Metric", list(METRICS), help="Drives the map and most charts.")
year = sb.selectbox("Year", ["All"] + YEARS, index=1 + YEARS.index(LAST_FULL))
quarter = sb.selectbox("Quarter", ["All", "Q1", "Q2", "Q3", "Q4"])
grp("Location")
region = sb.selectbox("Region", ["All regions"] + list(REGIONS))
state_opts = sorted(s for s in sq_all.State.unique() if region == "All regions" or STATE_REGION.get(s) == region)
state = sb.selectbox("State", ["All states"] + state_opts)
dist_opts = sorted(dt_all[dt_all.State == state].District.unique()) if state != "All states" else []
district = sb.selectbox("District", ["All districts"] + dist_opts, disabled=state == "All states",
                        help="Pick a state first.")
grp("Breakdown")
txn_types = sorted(at_all.TxnType.unique())
sel_types = sb.multiselect("Transaction type", txn_types, default=txn_types)
top_n = sb.selectbox("Top N", [5, 10, 15, 20], index=1)
trend_style = sb.selectbox("Trend chart style", ["Line", "Bar", "Area"])
grp("Growth and comparison")
start_year = sb.selectbox("CAGR start year", FULL_YEARS, index=1 if len(FULL_YEARS) > 1 else 0)
end_year = sb.selectbox("CAGR end year", FULL_YEARS, index=len(FULL_YEARS) - 1)
compare = sb.selectbox("Compare with state", ["None"] + sorted(sq_all.State.unique()))
sb.caption(f"Data runs to {sq_all.Period.max():%Y} Q{sq_all.Quarter[sq_all.Period.idxmax()]}. "
           f"Years after {LAST_FULL} are partial, so use like-for-like comparisons.")

col, fmt = METRICS[metric]

# ---------- scope ----------
scope = sq_all if region == "All regions" else sq_all[sq_all.Region == region]
if state != "All states":
    scope = scope[scope.State == state]
scope_label = state if state != "All states" else (f"{region} India" if region != "All regions" else "All India")
scope_p = period_filter(scope, year, quarter)
region_p = period_filter(sq_all if region == "All regions" else sq_all[sq_all.Region == region], year, quarter)

period_txt = ("All years" if year == "All" else str(year)) + ("" if quarter == "All" else f" · {quarter}")
st.markdown(
    f'<div class="hero"><h1>PhonePe Pulse Explorer</h1>'
    f'<p>How India pays: transactions, users and merchants across states and districts</p>'
    f'<div class="chips"><span class="chip">{scope_label}</span><span class="chip">{period_txt}</span>'
    f'<span class="chip">{metric}</span></div></div>', unsafe_allow_html=True)

if scope_p.empty:
    st.warning("No data for this combination of filters. Try a different year or quarter.")
    st.stop()

state_tbl = by_state(region_p)
summary = by_state(scope_p)
tot = dict(Amount=summary.Amount.sum(), Count=summary.Count.sum(),
           Users=summary.RegisteredUsers.sum(), Merchants=summary.RegisteredMerchants.sum())
tot["Ticket"] = tot["Amount"] / tot["Count"]


def yoy_amount():
    if year == "All" or year - 1 not in YEARS:
        return None
    cur = period_filter(scope, year, quarter)
    quarters = cur.Quarter.unique()
    prev = scope[(scope.Year == year - 1) & scope.Quarter.isin(quarters)]
    return cur.Amount.sum() / prev.Amount.sum() - 1 if prev.Amount.sum() > 0 else None


yoy = yoy_amount()
k = st.columns(5)
with k[0]:
    st.metric("Transaction amount", inr(tot["Amount"]), f"{yoy * 100:+.1f}% YoY" if yoy is not None else None)
with k[1]:
    st.metric("Transactions", num(tot["Count"]))
with k[2]:
    st.metric("Average ticket", inr(tot["Ticket"]))
with k[3]:
    st.metric("Registered users", num(tot["Users"]))
with k[4]:
    st.metric("Registered merchants", num(tot["Merchants"]))

_top = state_tbl.sort_values("Amount", ascending=False).iloc[0]
_extra = f" {scope_label} is {yoy * 100:+.1f}% on the same period last year." if yoy is not None else ""
st.markdown(f'<div class="insight"><b>{_top.State}</b> leads with {inr(_top.Amount)}, '
            f'{_top.Amount / state_tbl.Amount.sum() * 100:.0f}% of the amount in view.{_extra}</div>', unsafe_allow_html=True)

tab_over, tab_txn, tab_usr, tab_gro = st.tabs(["Overview", "Transactions", "Users and merchants", "Growth and insights"])


def style_trend(fig, y_title):
    fig.update_layout(margin=dict(l=6, r=18, t=50, b=26), legend_title_text="", yaxis_title=y_title, xaxis_title=None,
                      yaxis_tickformat="~s", hovermode="x unified", plot_bgcolor="white")
    fig.update_yaxes(gridcolor="#eee")
    return fig


def trend_chart(series, y_col, title):
    """series: dict label -> trend frame"""
    frames = [t.assign(Series=n) for n, t in series.items()]
    df = pd.concat(frames)
    kw = dict(x="Period", y=y_col, color="Series", color_discrete_sequence=CAT)
    if trend_style == "Bar":
        fig = px.bar(df, barmode="group", **kw)
    elif trend_style == "Area":
        fig = px.area(df, **kw)
    else:
        fig = px.line(df, markers=True, **kw)
    fig.update_layout(title=title, showlegend=len(series) > 1, legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
    return style_trend(fig, metric)


# ---------- Overview ----------
with tab_over:
    left, right = st.columns([3, 2])
    with left:
        m = state_tbl.copy()
        m["Value"] = m[col]
        centre, zoom = view_for((state,) if state != "All states" else tuple(sorted(m.State)))
        fig = px.choropleth_map(m, geojson=GEO, locations="State", featureidkey="properties.State", color="Value",
                                color_continuous_scale=SEQ, center=centre, zoom=zoom, map_style="white-bg",
                                opacity=0.95)
        fig.update_traces(customdata=np.stack([m[c] for c in ["Amount", "Count", "RegisteredUsers", "RegisteredMerchants"]], axis=-1),
                          hovertemplate="<b>%{location}</b><br>Amount: %{customdata[0]:.3s}<br>"
                                        "Transactions: %{customdata[1]:.3s}<br>Users: %{customdata[2]:.3s}<br>"
                                        "Merchants: %{customdata[3]:.3s}<extra></extra>",
                          marker_line_color="white", marker_line_width=0.8)
        fig.update_layout(height=600, margin=dict(l=6, r=18, t=50, b=26), title=f"{metric} by state",
                          coloraxis_colorbar=dict(title="", tickformat="~s", thickness=12, len=0.7))
        if state != "All states":
            fig.add_trace(go.Choroplethmap(geojson=GEO, locations=[state], z=[1], featureidkey="properties.State",
                                           showscale=False, colorscale=[[0, "rgba(0,0,0,0)"], [1, "rgba(0,0,0,0)"]],
                                           marker_line_color=AMBER, marker_line_width=3, hoverinfo="skip"))
        st.plotly_chart(fig, width="stretch")
    with right:
        top = state_tbl.nlargest(top_n, col).sort_values(col)
        fig = px.bar(top, x=col, y="State", orientation="h", color_discrete_sequence=[VIOLET])
        fig.update_layout(title=f"Top {top_n} states by {metric.lower()}", height=600,
                          margin=dict(l=6, r=18, t=50, b=26), xaxis_title=None, yaxis_title=None,
                          xaxis_tickformat="~s", plot_bgcolor="white")
        st.plotly_chart(fig, width="stretch")

    series = {scope_label: trend(scope)}
    if compare != "None":
        series[compare] = trend(sq_all[sq_all.State == compare])
    st.plotly_chart(trend_chart(series, col, f"{metric} by quarter"), width="stretch")

# ---------- Transactions ----------
with tab_txn:
    a, b = st.columns(2)
    at_scope = at_all if region == "All regions" else at_all[at_all.Region == region]
    if state != "All states":
        at_scope = at_scope[at_scope.State == state]
    at_scope = at_scope[at_scope.TxnType.isin(sel_types)]
    at_p = period_filter(at_scope, year, quarter)
    with a:
        mix = at_p.groupby("TxnType", as_index=False).TxnCount.sum()
        if mix.empty:
            st.info("Select at least one transaction type.")
        else:
            fig = px.pie(mix, names="TxnType", values="TxnCount", hole=0.55, color_discrete_sequence=CAT)
            fig.update_layout(title="Transactions by type", margin=dict(l=6, r=18, t=50, b=26))
            st.plotly_chart(fig, width="stretch")
    with b:
        mix_y = at_scope.groupby(["Year", "TxnType"], as_index=False).TxnCount.sum()
        if not mix_y.empty:
            fig = px.bar(mix_y, x="Year", y="TxnCount", color="TxnType",
                         color_discrete_sequence=CAT)
            fig.update_layout(barnorm="percent")
            fig.update_layout(title="Payment mix over the years (%)", margin=dict(l=6, r=18, t=50, b=26),
                              yaxis_title=None, xaxis_title=None, legend_title_text="", plot_bgcolor="white")
            fig.update_xaxes(type="category")
            st.plotly_chart(fig, width="stretch")
    st.caption("Payment types are available as counts only in the repository, so amounts are not split by type.")

    c, d = st.columns(2)
    dscope = dt_all if state == "All states" else dt_all[dt_all.State == state]
    if region != "All regions" and state == "All states":
        dscope = dscope[dscope.State.map(STATE_REGION) == region]
    dp = period_filter(dscope, year, quarter)
    dtop = (dp.groupby(["State", "District"], as_index=False).agg(Amount=("Amount", "sum"), Count=("Count", "sum"))
              .assign(Label=lambda x: x.District + " (" + x.State + ")"))
    dcol = "Amount" if col not in ("Amount", "Count") else col
    with c:
        top = dtop.nlargest(top_n, dcol).sort_values(dcol)
        fig = px.bar(top, x=dcol, y="Label", orientation="h", color_discrete_sequence=[TEAL])
        fig.update_layout(title=f"Top {top_n} districts by {'transaction ' + dcol.lower()}", height=420,
                          margin=dict(l=6, r=18, t=50, b=26), xaxis_title=None, yaxis_title=None,
                          xaxis_tickformat="~s", plot_bgcolor="white")
        st.plotly_chart(fig, width="stretch")
    with d:
        tm = state_tbl.assign(Region=lambda x: x.Region.fillna("Other"))
        fig = px.treemap(tm, path=["Region", "State"], values="Amount", color="Region", color_discrete_sequence=CAT)
        fig.update_layout(title="Share of transaction amount", height=420, margin=dict(l=6, r=18, t=50, b=26))
        st.plotly_chart(fig, width="stretch")

    if district != "All districts":
        dd = dt_all[(dt_all.State == state) & (dt_all.District == district)]
        st.subheader(f"District spotlight: {district}")
        ddp = period_filter(dd, year, quarter)
        s = st.columns(3)
        s[0].metric("Amount", inr(ddp.Amount.sum()))
        s[1].metric("Transactions", num(ddp.Count.sum()))
        s[2].metric("Registered users", num(ddp.sort_values("Period").RegisteredUsers.iloc[-1]) if not ddp.empty else "n/a")
        dtr = dd.sort_values("Period")
        fig = px.line(dtr, x="Period", y="Amount", markers=True, color_discrete_sequence=[VIOLET])
        fig.update_layout(title="Quarterly transaction amount", margin=dict(l=6, r=18, t=50, b=26))
        st.plotly_chart(style_trend(fig, "Amount"), width="stretch")

    st.download_button("Download state table (CSV)", state_tbl.to_csv(index=False), "phonepe_state_summary.csv", "text/csv")

# ---------- Users and merchants ----------
with tab_usr:
    a, b = st.columns([3, 2])
    with a:
        sc = state_tbl.dropna(subset=["AmountPerUser", "RegisteredMerchants"])
        fig = px.scatter(sc, x="RegisteredUsers", y="AmountPerUser", size="RegisteredMerchants", color="Region",
                         hover_name="State", size_max=45, color_discrete_sequence=CAT, log_x=True)
        fig.update_layout(title="Reach vs spend by state", legend_title_text="", legend=dict(orientation="v", yanchor="top", y=1, xanchor="left", x=1.01),
                          height=480, margin=dict(l=6, r=125, t=50, b=26), plot_bgcolor="white",
                          xaxis_title="Registered users (log scale; bubble size = merchants)", yaxis_title="Amount per user (₹)",
                          xaxis=dict(tickvals=[1e4, 1e5, 1e6, 1e7, 1e8], ticktext=["10K", "100K", "1M", "10M", "100M"],
                                     minor=dict(showgrid=False, ticks=""), gridcolor="#eee8f6"),
                          yaxis_tickformat="~s")
        st.plotly_chart(fig, width="stretch")
    with b:
        tu = state_tbl.nlargest(top_n, "RegisteredUsers").sort_values("RegisteredUsers")
        fig = px.bar(tu, x="RegisteredUsers", y="State", orientation="h", color_discrete_sequence=[VIOLET])
        fig.update_layout(title=f"Top {top_n} states by registered users", height=480,
                          margin=dict(l=6, r=18, t=50, b=26), xaxis_title=None, yaxis_title=None,
                          xaxis_tickformat="~s", plot_bgcolor="white")
        st.plotly_chart(fig, width="stretch")

    c, d = st.columns(2)
    du = dscope.copy()
    du = period_filter(du, year, quarter)
    du = du.sort_values("Period").groupby(["State", "District"]).tail(1)
    du = du.assign(Label=du.District + " (" + du.State + ")").nlargest(top_n, "RegisteredUsers").sort_values("RegisteredUsers")
    with c:
        fig = px.bar(du, x="RegisteredUsers", y="Label", orientation="h", color_discrete_sequence=[TEAL])
        fig.update_layout(title=f"Top {top_n} districts by registered users", margin=dict(l=6, r=18, t=50, b=26),
                          xaxis_title=None, yaxis_title=None, xaxis_tickformat="~s", plot_bgcolor="white")
        st.plotly_chart(fig, width="stretch")
    with d:
        eng = state_tbl.dropna(subset=["TxnsPerUser"]).nlargest(top_n, "TxnsPerUser").sort_values("TxnsPerUser")
        fig = px.bar(eng, x="TxnsPerUser", y="State", orientation="h", color_discrete_sequence=[AMBER])
        fig.update_layout(title=f"Top {top_n} states by transactions per user", margin=dict(l=6, r=18, t=50, b=26),
                          xaxis_title=None, yaxis_title=None, plot_bgcolor="white")
        st.plotly_chart(fig, width="stretch")
    st.caption("Registered users and merchants are cumulative, so the latest quarter in the selected period is used.")

# ---------- Growth and insights ----------
with tab_gro:
    ann = scope[scope.Year.isin(FULL_YEARS)].groupby("Year", as_index=False).agg(
        Amount=("Amount", "sum"), Count=("Count", "sum"))
    ann["YoY"] = ann.Amount.pct_change()
    a, b = st.columns(2)
    with a:
        fig = px.bar(ann.dropna(), x="Year", y="YoY", text=ann.dropna().YoY.map(lambda v: f"{v * 100:.0f}%"),
                     color_discrete_sequence=[VIOLET])
        fig.update_layout(title=f"Year-on-year growth in amount ({scope_label})", height=600, margin=dict(l=6, r=18, t=50, b=26),
                          yaxis_tickformat=".0%", yaxis_title=None, xaxis_title=None, plot_bgcolor="white")
        fig.update_xaxes(type="category")
        st.plotly_chart(fig, width="stretch")
    with b:
        n = end_year - start_year
        if n <= 0:
            st.info("Pick an end year later than the start year to see CAGR.")
        else:
            def yr(df, c, y): return df.loc[df.Year == y, c].sum()
            def users_at(y):
                s = scope[scope.Year == y]
                return s[s.Period == s.Period.max()].RegisteredUsers.sum()
            st.markdown(f"**Compound annual growth, {start_year} to {end_year}**")
            g = st.columns(3)
            g[0].metric("Amount", f"{cagr(yr(scope, 'Amount', start_year), yr(scope, 'Amount', end_year), n) * 100:,.1f}%")
            g[1].metric("Transactions", f"{cagr(yr(scope, 'Count', start_year), yr(scope, 'Count', end_year), n) * 100:,.1f}%")
            g[2].metric("Registered users", f"{cagr(users_at(start_year), users_at(end_year), n) * 100:,.1f}%")
            st.caption("Per year, compounded. Only complete calendar years are offered.")
        fig = px.line(ann, x="Year", y="Amount", markers=True, color_discrete_sequence=[TEAL])
        fig.update_layout(title="Annual transaction amount", margin=dict(l=6, r=18, t=50, b=26), plot_bgcolor="white")
        fig.update_xaxes(type="category")
        st.plotly_chart(style_trend(fig, "Amount"), width="stretch")

    reg_scope = sq_all if region == "All regions" else sq_all[sq_all.Region == region]
    ann_state = reg_scope[reg_scope.Year.isin(FULL_YEARS)].groupby(["State", "Year"], as_index=False).Amount.sum()
    piv = ann_state.pivot(index="State", columns="Year", values="Amount")
    yoy_m = piv.pct_change(axis=1).drop(columns=piv.columns[0])
    order = piv[FULL_YEARS[-1]].nlargest(top_n).index
    hm = yoy_m.loc[order]
    fig = px.imshow((hm * 100).round(0), text_auto=True, aspect="auto", color_continuous_scale=SEQ,
                    zmin=0, zmax=150)
    fig.update_layout(title=f"YoY growth (%) in amount: top {top_n} states by {FULL_YEARS[-1]} amount",
                      margin=dict(l=6, r=18, t=50, b=26), coloraxis_showscale=False, xaxis_title=None, yaxis_title=None)
    fig.update_xaxes(type="category")
    st.plotly_chart(fig, width="stretch")

    n = end_year - start_year
    if n > 0 and len(piv) > 1:
        cg = piv[[start_year, end_year]].dropna()
        cg = cg[cg[start_year] >= 1e8]
        cg["CAGR"] = (cg[end_year] / cg[start_year]) ** (1 / n) - 1
        fastest = cg.nlargest(top_n, "CAGR").sort_values("CAGR").reset_index()
        fig = px.bar(fastest, x="CAGR", y="State", orientation="h", color_discrete_sequence=[AMBER])
        fig.update_layout(title=f"Fastest-growing states by amount CAGR, {start_year} to {end_year}",
                          margin=dict(l=6, r=18, t=50, b=26), xaxis_tickformat=".0%", xaxis_title=None,
                          yaxis_title=None, plot_bgcolor="white")
        st.plotly_chart(fig, width="stretch")
        st.caption("States with under ₹10 Cr in the start year are left out because their percentages swing wildly.")

    st.subheader("Key takeaways for this selection")
    pts = []
    tt = state_tbl.sort_values("Amount", ascending=False)
    pts.append(f"{tt.State.iloc[0]} leads on transaction amount at {inr(tt.Amount.iloc[0])}, "
               f"{tt.Amount.iloc[0] / tt.Amount.sum() * 100:.1f}% of the total shown.")
    top5 = tt.Amount.head(5).sum() / tt.Amount.sum() * 100
    pts.append(f"The five biggest states account for {top5:.0f}% of the amount, so activity is concentrated.")
    uu = state_tbl.sort_values("RegisteredUsers", ascending=False)
    pts.append(f"{uu.State.iloc[0]} has the most registered users ({num(uu.RegisteredUsers.iloc[0])}), "
               f"while {tt.State.iloc[0]} leads on amount; compare them in the Reach vs spend chart.")
    tk = state_tbl.dropna(subset=["AvgTicket"])
    pts.append(f"Average ticket size is highest in {tk.sort_values('AvgTicket').State.iloc[-1]} "
               f"({inr(tk.AvgTicket.max())}) and lowest in {tk.sort_values('AvgTicket').State.iloc[0]} ({inr(tk.AvgTicket.min())}).")
    if len(ann.dropna()) > 1:
        pts.append(f"Yearly growth has slowed from {ann.YoY.dropna().iloc[0] * 100:,.0f}% in {int(ann.dropna().Year.iloc[0])} "
                   f"to {ann.YoY.iloc[-1] * 100:,.0f}% in {int(ann.Year.iloc[-1])} as the base got larger.")
    for p in pts:
        st.markdown(f'<div class="insight">{p}</div>', unsafe_allow_html=True)

st.markdown('<p style="text-align:center;color:#8d82a3;font-size:.8rem;margin-top:28px">'
            'Source: PhonePe Pulse open data (github.com/PhonePe/pulse). Users and merchants are cumulative; '
            'the latest year is partial.</p>', unsafe_allow_html=True)
