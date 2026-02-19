"""
Italian Equity Market Heatmap — Streamlit App
FTSE MIB Treemap Dashboard
Author: Claude / Anthropic
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import yfinance as yf
from datetime import datetime, timedelta
import time

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Italian Market Heatmap",
    page_icon="🇮🇹",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# CUSTOM CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;700;800&family=DM+Sans:wght@300;400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: #0d0f14;
    color: #e8e8e8;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 1rem;
    max-width: 100%;
}

h1, h2, h3 {
    font-family: 'Syne', sans-serif;
    font-weight: 800;
}

.main-title {
    font-family: 'Syne', sans-serif;
    font-size: 2.2rem;
    font-weight: 800;
    letter-spacing: -0.03em;
    color: #ffffff;
    line-height: 1.1;
    margin-bottom: 0.1rem;
}

.subtitle {
    font-family: 'DM Sans', sans-serif;
    font-size: 0.85rem;
    font-weight: 300;
    color: #6b7280;
    margin-bottom: 1.2rem;
    letter-spacing: 0.05em;
    text-transform: uppercase;
}

.timestamp-badge {
    display: inline-block;
    background: #1a1d25;
    border: 1px solid #2a2d38;
    border-radius: 6px;
    padding: 4px 12px;
    font-size: 0.75rem;
    color: #9ca3af;
    font-family: 'DM Mono', monospace;
    margin-bottom: 1rem;
}

.metric-card {
    background: #13151c;
    border: 1px solid #1e2130;
    border-radius: 10px;
    padding: 14px 18px;
    margin-bottom: 8px;
}

.metric-label {
    font-size: 0.7rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #6b7280;
    margin-bottom: 2px;
}

.metric-value {
    font-family: 'Syne', sans-serif;
    font-size: 1.3rem;
    font-weight: 700;
    color: #ffffff;
}

.metric-change-pos { color: #22c55e; }
.metric-change-neg { color: #ef4444; }

.sidebar-section {
    font-family: 'Syne', sans-serif;
    font-size: 0.75rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #4b5563;
    margin: 16px 0 6px 0;
}

.stSelectbox > div > div {
    background: #13151c;
    border-color: #2a2d38;
    color: #e8e8e8;
}

.stMultiSelect > div > div {
    background: #13151c;
    border-color: #2a2d38;
}

section[data-testid="stSidebar"] {
    background: #0a0c10;
    border-right: 1px solid #1e2130;
}

section[data-testid="stSidebar"] .block-container {
    padding-top: 2rem;
}

.legend-bar {
    display: flex;
    align-items: center;
    gap: 8px;
    margin: 8px 0;
    font-size: 0.72rem;
    color: #6b7280;
}

.legend-gradient {
    height: 8px;
    width: 160px;
    border-radius: 4px;
    background: linear-gradient(to right, #ef4444, #1a1d25, #22c55e);
}

div[data-testid="stAlert"] {
    background: #13151c;
    border: 1px solid #2a2d38;
    border-radius: 8px;
}

.info-note {
    background: #13151c;
    border-left: 3px solid #3b82f6;
    border-radius: 4px;
    padding: 10px 14px;
    font-size: 0.78rem;
    color: #9ca3af;
    margin-top: 12px;
    line-height: 1.5;
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# FTSE MIB UNIVERSE — Sector / Industry / Ticker
# ─────────────────────────────────────────────
FTSE_MIB = [
    # ── FINANCIALS — Banks ──────────────────────────────────────────────────
    {"ticker": "UCG.MI",   "name": "UniCredit",                 "sector": "Financials",             "industry": "Banks"},
    {"ticker": "ISP.MI",   "name": "Intesa Sanpaolo",           "sector": "Financials",             "industry": "Banks"},
    {"ticker": "BAMI.MI",  "name": "Banco BPM",                 "sector": "Financials",             "industry": "Banks"},
    {"ticker": "MB.MI",    "name": "Mediobanca",                "sector": "Financials",             "industry": "Banks"},
    {"ticker": "BPE.MI",   "name": "BPER Banca",                "sector": "Financials",             "industry": "Banks"},
    {"ticker": "BMPS.MI",  "name": "Monte dei Paschi di Siena", "sector": "Financials",             "industry": "Banks"},
    {"ticker": "BPSO.MI",  "name": "Banca Pop. di Sondrio",     "sector": "Financials",             "industry": "Banks"},
    # ── FINANCIALS — Insurance ──────────────────────────────────────────────
    {"ticker": "G.MI",     "name": "Generali",                  "sector": "Financials",             "industry": "Insurance"},
    {"ticker": "UNI.MI",   "name": "Unipol",                    "sector": "Financials",             "industry": "Insurance"},
    # ── FINANCIALS — Asset Management ──────────────────────────────────────
    {"ticker": "BMED.MI",  "name": "Banca Mediolanum",          "sector": "Financials",             "industry": "Asset Management"},
    {"ticker": "FBK.MI",   "name": "FinecoBank",                "sector": "Financials",             "industry": "Asset Management"},
    {"ticker": "AZM.MI",   "name": "Azimut Holding",            "sector": "Financials",             "industry": "Asset Management"},
    # ── ENERGY ─────────────────────────────────────────────────────────────
    {"ticker": "ENI.MI",   "name": "Eni",                       "sector": "Energy",                 "industry": "Oil & Gas"},
    {"ticker": "SPM.MI",   "name": "Saipem",                    "sector": "Energy",                 "industry": "Oil Services"},
    # ── UTILITIES ──────────────────────────────────────────────────────────
    {"ticker": "ENEL.MI",  "name": "Enel",                      "sector": "Utilities",              "industry": "Electric Utilities"},
    {"ticker": "TRN.MI",   "name": "Terna",                     "sector": "Utilities",              "industry": "Electric Utilities"},
    {"ticker": "A2A.MI",   "name": "A2A",                       "sector": "Utilities",              "industry": "Multi-Utilities"},
    {"ticker": "HER.MI",   "name": "Hera",                      "sector": "Utilities",              "industry": "Multi-Utilities"},
    {"ticker": "SRG.MI",   "name": "Snam",                      "sector": "Utilities",              "industry": "Gas Utilities"},
    {"ticker": "IG.MI",    "name": "Italgas",                   "sector": "Utilities",              "industry": "Gas Utilities"},
    # ── INDUSTRIALS ────────────────────────────────────────────────────────
    {"ticker": "LDO.MI",   "name": "Leonardo",                  "sector": "Industrials",            "industry": "Aerospace & Defense"},
    {"ticker": "FCT.MI",   "name": "Fincantieri",               "sector": "Industrials",            "industry": "Shipbuilding"},
    {"ticker": "PRY.MI",   "name": "Prysmian",                  "sector": "Industrials",            "industry": "Cables & Wires"},
    {"ticker": "PST.MI",   "name": "Poste Italiane",            "sector": "Industrials",            "industry": "Postal Services"},
    {"ticker": "IVG.MI",   "name": "Iveco Group",               "sector": "Industrials",            "industry": "Commercial Vehicles"},
    {"ticker": "IP.MI",    "name": "Interpump Group",           "sector": "Industrials",            "industry": "Machinery"},
    {"ticker": "BZU.MI",   "name": "Buzzi",                     "sector": "Industrials",            "industry": "Building Materials"},
    # ── CONSUMER DISCRETIONARY ─────────────────────────────────────────────
    {"ticker": "RACE.MI",  "name": "Ferrari",                   "sector": "Consumer Discretionary", "industry": "Automobiles"},
    {"ticker": "STLAM.MI", "name": "Stellantis",                "sector": "Consumer Discretionary", "industry": "Automobiles"},
    {"ticker": "MONC.MI",  "name": "Moncler",                   "sector": "Consumer Discretionary", "industry": "Luxury Goods"},
    {"ticker": "BC.MI",    "name": "Brunello Cucinelli",        "sector": "Consumer Discretionary", "industry": "Luxury Goods"},
    {"ticker": "PIRC.MI",  "name": "Pirelli",                   "sector": "Consumer Discretionary", "industry": "Auto Parts"},
    # ── CONSUMER STAPLES ───────────────────────────────────────────────────
    {"ticker": "CPR.MI",   "name": "Campari",                   "sector": "Consumer Staples",       "industry": "Beverages"},
    # ── TECHNOLOGY ─────────────────────────────────────────────────────────
    {"ticker": "STMMI.MI", "name": "STMicroelectronics",        "sector": "Technology",             "industry": "Semiconductors"},
    {"ticker": "NEXI.MI",  "name": "Nexi",                      "sector": "Technology",             "industry": "Fintech"},
    # ── COMMUNICATION SERVICES ─────────────────────────────────────────────
    {"ticker": "TITR.MI",  "name": "Telecom Italia",            "sector": "Communication Services", "industry": "Telecom"},
    {"ticker": "INW.MI",   "name": "Inwit",                     "sector": "Communication Services", "industry": "Tower Operators"},
    # ── HEALTHCARE ─────────────────────────────────────────────────────────
    {"ticker": "REC.MI",   "name": "Recordati",                 "sector": "Healthcare",             "industry": "Pharma"},
    {"ticker": "AMP.MI",   "name": "Amplifon",                  "sector": "Healthcare",             "industry": "Medical Devices"},
    {"ticker": "DIA.MI",   "name": "DiaSorin",                  "sector": "Healthcare",             "industry": "Diagnostics"},
]

# Deduplicate
seen = set()
FTSE_MIB_CLEAN = []
for item in FTSE_MIB:
    if item["ticker"] not in seen:
        seen.add(item["ticker"])
        FTSE_MIB_CLEAN.append(item)


# ─────────────────────────────────────────────
# DATA FETCHING
# ─────────────────────────────────────────────
@st.cache_data(ttl=300, show_spinner=False)
def fetch_market_data(tickers: list[str]) -> pd.DataFrame:
    """
    Fetch daily price change % and market cap from Yahoo Finance.
    Uses 5-day window to reliably get previous close.
    TTL: 5 minutes (300 seconds)
    """
    rows = []
    errors = []

    # Batch download for speed
    try:
        raw = yf.download(
            tickers,
            period="5d",
            auto_adjust=True,
            progress=False,
            threads=True,
        )
    except Exception as e:
        st.error(f"Download error: {e}")
        return pd.DataFrame()

    close = raw["Close"] if isinstance(raw.columns, pd.MultiIndex) else raw[["Close"]]

    for t in tickers:
        try:
            if t in close.columns:
                series = close[t].dropna()
            else:
                series = close.dropna()

            if len(series) < 2:
                errors.append(t)
                continue

            prev_close = float(series.iloc[-2])
            last_close = float(series.iloc[-1])
            pct_change = ((last_close - prev_close) / prev_close) * 100

            rows.append({
                "ticker": t,
                "last_close": round(last_close, 2),
                "pct_change": round(pct_change, 2),
            })
        except Exception:
            errors.append(t)

    df = pd.DataFrame(rows)

    # Market cap via yf.Ticker (slower — run per stock)
    caps = {}
    for t in df["ticker"].tolist():
        try:
            info = yf.Ticker(t).fast_info
            caps[t] = getattr(info, "market_cap", None)
        except Exception:
            caps[t] = None

    df["market_cap"] = df["ticker"].map(caps)

    # Fallback: assign synthetic cap based on index order if missing
    df["market_cap"] = df["market_cap"].fillna(
        df["last_close"] * 1e8  # rough placeholder
    )

    if errors:
        pass  # silently skip failed tickers

    return df


def build_universe(meta: list[dict]) -> pd.DataFrame:
    """Merge metadata with live market data."""
    meta_df = pd.DataFrame(meta)
    tickers = meta_df["ticker"].tolist()

    with st.spinner("Fetching live market data from Yahoo Finance…"):
        market_df = fetch_market_data(tickers)

    if market_df.empty:
        st.error("Could not retrieve market data. Please try again in a moment.")
        st.stop()

    df = meta_df.merge(market_df, on="ticker", how="inner")
    return df


# ─────────────────────────────────────────────
# COLOR MAPPING
# ─────────────────────────────────────────────
def pct_to_color(pct: float, vmin: float = -4.0, vmax: float = 4.0) -> str:
    """Map a pct_change value to a hex color on a red→dark→green scale."""
    t = max(0.0, min(1.0, (pct - vmin) / (vmax - vmin)))
    if t < 0.5:
        # red → dark
        r = int(239 * (1 - 2*t) + 30 * 2*t)
        g = int(68  * (1 - 2*t) + 30 * 2*t)
        b = int(68  * (1 - 2*t) + 30 * 2*t)
    else:
        # dark → green
        tt = (t - 0.5) * 2
        r = int(30 * (1 - tt) + 34  * tt)
        g = int(30 * (1 - tt) + 197 * tt)
        b = int(30 * (1 - tt) + 94  * tt)
    return f"rgb({r},{g},{b})"


# ─────────────────────────────────────────────
# TREEMAP BUILDER
# ─────────────────────────────────────────────
def build_treemap(df: pd.DataFrame, selected_sectors: list[str]) -> go.Figure:
    import plotly.express as px

    if selected_sectors:
        df = df[df["sector"].isin(selected_sectors)]

    if df.empty:
        st.warning("No data available for the selected filters.")
        return go.Figure()

    # Build flat dataframe for px.treemap path approach
    plot_df = df.copy()
    plot_df["root"] = "FTSE MIB"

    # Color each row
    plot_df["color"] = plot_df["pct_change"].apply(pct_to_color)

    # Label shown inside the box
    plot_df["label"] = plot_df.apply(
        lambda r: f"{r['ticker'].split('.')[0]}\n{'+' if r['pct_change']>=0 else ''}{r['pct_change']:.2f}%",
        axis=1
    )

    # Hover text
    plot_df["hover"] = plot_df.apply(
        lambda r: (
            f"<b>{r['name']}</b><br>"
            f"Ticker: {r['ticker']}<br>"
            f"Sector: {r['sector']} › {r['industry']}<br>"
            f"Change: {'+' if r['pct_change']>=0 else ''}{r['pct_change']:.2f}%<br>"
            f"Mkt Cap: €{r['market_cap']/1e9:.2f}B<br>"
            f"Price: €{r['last_close']:.2f}"
        ), axis=1
    )

    fig = px.treemap(
        plot_df,
        path=["root", "sector", "industry", "name"],
        values="market_cap",
        color="pct_change",
        color_continuous_scale=[
            [0.0,  "rgb(180,30,30)"],
            [0.35, "rgb(120,20,20)"],
            [0.5,  "rgb(25,27,35)"],
            [0.65, "rgb(20,100,50)"],
            [1.0,  "rgb(30,190,90)"],
        ],
        range_color=[-4, 4],
        custom_data=["ticker", "pct_change", "market_cap", "sector", "industry", "last_close", "hover"],
    )

    fig.update_traces(
        hovertemplate="%{customdata[6]}<extra></extra>",
        texttemplate="<b>%{label}</b>",
        textfont=dict(family="DM Sans, sans-serif", size=13, color="#ffffff"),
        marker=dict(
            line=dict(width=1.5, color="#0d0f14"),
            pad=dict(t=24, l=4, r=4, b=4),
        ),
        root_color="#0d0f14",
    )

    fig.update_layout(
        paper_bgcolor="#0d0f14",
        plot_bgcolor="#0d0f14",
        margin=dict(t=8, l=0, r=0, b=0),
        height=700,
        font=dict(family="DM Sans, sans-serif", color="#e8e8e8"),
        showlegend=False,
        coloraxis_showscale=False,
    )

    return fig


# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="main-title" style="font-size:1.4rem;">🇮🇹 Italian Market</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Heatmap Dashboard</div>', unsafe_allow_html=True)

    st.markdown('<div class="sidebar-section">Universe</div>', unsafe_allow_html=True)
    universe = st.selectbox(
        "Index",
        ["FTSE MIB (40 stocks)"],
        label_visibility="collapsed",
    )

    st.markdown('<div class="sidebar-section">Filter by Sector</div>', unsafe_allow_html=True)
    all_sectors = sorted(set(s["sector"] for s in FTSE_MIB_CLEAN))
    selected_sectors = st.multiselect(
        "Sectors",
        all_sectors,
        default=[],
        placeholder="All sectors",
        label_visibility="collapsed",
    )

    st.markdown('<div class="sidebar-section">Color Scale</div>', unsafe_allow_html=True)
    col_min, col_max = st.slider(
        "% Range",
        min_value=-10.0,
        max_value=10.0,
        value=(-4.0, 4.0),
        step=0.5,
        label_visibility="collapsed",
    )

    st.markdown("""
    <div class="legend-bar">
        <span>-{v}%</span>
        <div class="legend-gradient"></div>
        <span>+{v}%</span>
    </div>
    """.format(v=int(abs(col_max))), unsafe_allow_html=True)

    st.markdown("---")
    refresh = st.button("⟳ Refresh Data", use_container_width=True)

    st.markdown("""
    <div class="info-note">
        <b>Data source:</b> Yahoo Finance via <code>yfinance</code><br>
        <b>Refresh:</b> Auto-cached for 5 minutes<br>
        <b>Coverage:</b> FTSE MIB constituents<br>
        <b>Prices:</b> Previous session close
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# MAIN CONTENT
# ─────────────────────────────────────────────
if refresh:
    st.cache_data.clear()

# Header
col_title, col_meta = st.columns([3, 1])
with col_title:
    st.markdown('<div class="main-title">Italian Equity Market Heatmap</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">FTSE MIB · Sector → Industry → Stock · Sized by Market Cap · Colored by Daily Change</div>', unsafe_allow_html=True)

now_str = datetime.now().strftime("%d %b %Y, %H:%M:%S")
with col_meta:
    st.markdown(f'<div class="timestamp-badge">Last update: {now_str} CET</div>', unsafe_allow_html=True)

# Load data
df = build_universe(FTSE_MIB_CLEAN)

# KPI row
k1, k2, k3, k4 = st.columns(4)

total_cap = df["market_cap"].sum() / 1e12
avg_chg = np.average(df["pct_change"], weights=df["market_cap"])
gainers = (df["pct_change"] > 0).sum()
losers = (df["pct_change"] < 0).sum()

sign = "+" if avg_chg >= 0 else ""
chg_cls = "metric-change-pos" if avg_chg >= 0 else "metric-change-neg"

with k1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Market Cap (Total)</div>
        <div class="metric-value">€{total_cap:.2f}T</div>
    </div>""", unsafe_allow_html=True)

with k2:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Mkt-Weighted Avg Change</div>
        <div class="metric-value {chg_cls}">{sign}{avg_chg:.2f}%</div>
    </div>""", unsafe_allow_html=True)

with k3:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Gainers / Losers</div>
        <div class="metric-value"><span class="metric-change-pos">{gainers}↑</span> / <span class="metric-change-neg">{losers}↓</span></div>
    </div>""", unsafe_allow_html=True)

with k4:
    top = df.nlargest(1, "pct_change").iloc[0]
    top_sign = "+" if top["pct_change"] >= 0 else ""
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Top Mover</div>
        <div class="metric-value" style="font-size:1rem">{top['name']} <span class="metric-change-pos">{top_sign}{top['pct_change']:.2f}%</span></div>
    </div>""", unsafe_allow_html=True)

# Treemap
fig = build_treemap(df, selected_sectors)
fig.update_layout(modebar_remove=["toImage", "zoom", "pan", "select", "lasso", "zoomIn", "zoomOut", "autoScale", "resetScale"])
st.plotly_chart(fig, use_container_width=True)

# Sector breakdown table (collapsible)
with st.expander("📊 Sector Performance Breakdown"):
    sector_tbl = (
        df.groupby("sector")[["pct_change", "market_cap", "name"]]
        .apply(lambda g: pd.Series({
            "Stocks": len(g),
            "Avg Change (%)": round(np.average(g["pct_change"], weights=g["market_cap"]), 2),
            "Best": f"{g.nlargest(1,'pct_change')['name'].values[0]} ({g.nlargest(1,'pct_change')['pct_change'].values[0]:+.2f}%)",
            "Worst": f"{g.nsmallest(1,'pct_change')['name'].values[0]} ({g.nsmallest(1,'pct_change')['pct_change'].values[0]:+.2f}%)",
            "Market Cap (€B)": round(g["market_cap"].sum() / 1e9, 1),
        }), include_groups=False)
        .reset_index()
        .sort_values("Avg Change (%)", ascending=False)
    )
    st.dataframe(
        sector_tbl,
        use_container_width=True,
        hide_index=True,
    )

# All stocks table
with st.expander("🔎 All Stocks Data"):
    display_df = df[["name", "ticker", "sector", "industry", "pct_change", "last_close", "market_cap"]].copy()
    display_df.columns = ["Company", "Ticker", "Sector", "Industry", "Change (%)", "Last Price (€)", "Market Cap (€)"]
    display_df["Market Cap (€)"] = display_df["Market Cap (€)"].apply(lambda x: f"€{x/1e9:.2f}B")
    display_df["Change (%)"] = display_df["Change (%)"].apply(lambda x: f"{x:+.2f}%")
    st.dataframe(display_df, use_container_width=True, hide_index=True)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align:center; color:#374151; font-size:0.72rem; font-family:'DM Sans',sans-serif; padding: 4px 0 8px;">
    Data via Yahoo Finance · Not financial advice · Italian Market Heatmap · Built with Streamlit & Plotly
</div>
""", unsafe_allow_html=True)
