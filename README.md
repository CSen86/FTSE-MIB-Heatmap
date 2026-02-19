# 🇮🇹 Italian Market Heatmap

An S&P 500-style interactive treemap for the Italian equity market (FTSE MIB), built with Streamlit + Plotly + Yahoo Finance.

---

## 1. App Architecture

```
┌─────────────────────────────────────────────┐
│              Streamlit Frontend              │
│  Sidebar filters ─── KPI cards ─── Treemap  │
│  Sector table ─────────── Raw data table    │
└────────────────────┬────────────────────────┘
                     │
┌────────────────────▼────────────────────────┐
│              Data Pipeline Layer             │
│  FTSE_MIB_CLEAN (static metadata)           │
│       │                                     │
│  fetch_market_data()  ◄── @st.cache_data   │
│       │  yfinance batch download (5d)       │
│       │  yf.Ticker.fast_info → market_cap  │
│       ▼                                     │
│  build_universe()  → merged DataFrame       │
└────────────────────┬────────────────────────┘
                     │
┌────────────────────▼────────────────────────┐
│              Visualization Layer             │
│  build_treemap(df)                          │
│    Hierarchy:  Root → Sector → Industry     │
│                              → Company      │
│    Size:    market_cap (branchvalues=total) │
│    Color:   pct_to_color(pct_change)        │
│    Hover:   name, ticker, sector, %, cap    │
└─────────────────────────────────────────────┘
```

---

## 2. Data Pipeline Design

### Sources
| Data | Source | Method |
|------|--------|--------|
| Price / % change | Yahoo Finance | `yfinance.download()` (5-day window) |
| Market cap | Yahoo Finance | `yf.Ticker(t).fast_info.market_cap` |
| Sector / Industry | Hardcoded (GICS-like) | `FTSE_MIB_CLEAN` dict list |
| Company list | Hardcoded | `FTSE_MIB_CLEAN` (FTSE MIB ~40 tickers) |

### Refresh Strategy
- `@st.cache_data(ttl=300)` — data cached for 5 minutes per session
- Manual "Refresh" button clears cache on demand
- `yfinance` fetches last 5 days and computes: `pct_change = (close[-1] - close[-2]) / close[-2] * 100`

### Limitations
- Yahoo Finance free tier: no intraday, throttling possible under heavy load
- Market cap via `fast_info` can be stale (updated once/day)
- Sector/industry classification is manually curated (not from a live GICS feed)
- Some smaller constituents may have missing data; they are silently dropped

---

## 3. Treemap Logic

### Size (Rectangle Area)
Each company rectangle area is **proportional to its market capitalization**:
```python
values = [market_cap]          # company nodes
branchvalues = "total"          # Plotly sums children to size parents
```
Parent sectors and industries are sized automatically as the sum of their children.

### Color (Red–Green Scale)
```python
def pct_to_color(pct, vmin=-4.0, vmax=4.0):
    t = clamp((pct - vmin) / (vmax - vmin), 0, 1)
    # t < 0.5 → interpolate red → dark
    # t > 0.5 → interpolate dark → green
```
- `pct_change < -4%` → deep red
- `pct_change ≈ 0%` → near-black (neutral)
- `pct_change > +4%` → deep green
- Scale bounds configurable via sidebar slider

### Hierarchy
```
ITALY (root)
 └── Financials (sector)
      └── Banks (industry)
           ├── UCG.MI – UniCredit  (+1.2%)
           └── ISP.MI – Intesa     (+0.8%)
```

---

## 4. Running the App

```bash
# Install deps
pip install -r requirements.txt

# Run locally
streamlit run app.py
```

### Deploy to Streamlit Cloud
1. Push to a public GitHub repo
2. Connect at https://share.streamlit.io
3. Set main file to `app.py`
4. No secrets needed (Yahoo Finance is public)

---

## 5. Limitations & Extensions

### Current Limitations
- FTSE MIB only (~40 stocks, hardcoded list)
- End-of-day data only (no intraday)
- Sector metadata is manually maintained
- Yahoo Finance throttles under high load
- Market cap may reflect previous session

### Possible Extensions (Not Implemented)
| Feature | Approach |
|---------|----------|
| FTSE Italia All Share (200+ stocks) | Extend `FTSE_MIB_CLEAN`, Borsa Italiana CSV |
| Historical playback | Date slider + `yfinance` historical data |
| Intraday mode | Yahoo Finance 1m/5m interval |
| GICS-compliant classification | Bloomberg/Refinitiv API or manual CSV |
| Benchmark vs FTSEMIB index | Add `FTSEMIB.MI` to download |
| Fundamentals drill-down | P/E, EV/EBITDA from `yf.Ticker.info` |
| Search bar | Streamlit `st.text_input` + filter |
| Performance vs. 52w high/low | Extend price history fetch |
