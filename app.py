import streamlit as st
import anthropic
import json
import pandas as pd
from datetime import datetime

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="NSE Insider Radar",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@300;400;500;600;700&family=Space+Grotesk:wght@400;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'IBM Plex Mono', monospace;
}

.stApp {
    background-color: #0a0d12;
    color: #e2e8f0;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #0d1117 !important;
    border-right: 1px solid #1e293b;
}

/* Header */
.nse-header {
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 12px 0 24px 0;
    border-bottom: 1px solid #1e293b;
    margin-bottom: 24px;
}
.nse-accent-bar {
    width: 8px;
    height: 40px;
    background: linear-gradient(180deg, #f6ad55, #ed8936);
    border-radius: 2px;
    flex-shrink: 0;
}
.nse-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 26px;
    font-weight: 700;
    color: #f1f5f9;
    letter-spacing: -0.02em;
    margin: 0;
}
.nse-subtitle {
    font-size: 11px;
    color: #475569;
    letter-spacing: 0.1em;
    margin-top: 2px;
}

/* Metric cards */
.metric-card {
    background: #0d1117;
    border: 1px solid #1e293b;
    border-radius: 6px;
    padding: 18px 20px;
}
.metric-label {
    font-size: 9px;
    color: #475569;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    margin-bottom: 6px;
}
.metric-value {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 24px;
    font-weight: 700;
}
.metric-sub {
    font-size: 10px;
    color: #374151;
    margin-top: 2px;
}

/* Chips */
.chip-buy {
    display: inline-block;
    background: rgba(74,222,128,0.12);
    color: #4ade80;
    border: 1px solid rgba(74,222,128,0.25);
    padding: 2px 10px;
    border-radius: 3px;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.06em;
}
.chip-sell {
    display: inline-block;
    background: rgba(248,113,113,0.12);
    color: #f87171;
    border: 1px solid rgba(248,113,113,0.25);
    padding: 2px 10px;
    border-radius: 3px;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.06em;
}
.chip-high {
    display: inline-block;
    background: rgba(246,173,85,0.15);
    color: #f6ad55;
    border: 1px solid rgba(246,173,85,0.3);
    padding: 2px 10px;
    border-radius: 3px;
    font-size: 11px;
    font-weight: 600;
}
.chip-medium {
    display: inline-block;
    background: rgba(147,197,253,0.1);
    color: #93c5fd;
    border: 1px solid rgba(147,197,253,0.2);
    padding: 2px 10px;
    border-radius: 3px;
    font-size: 11px;
    font-weight: 600;
}
.chip-low {
    display: inline-block;
    background: rgba(100,116,139,0.1);
    color: #64748b;
    border: 1px solid rgba(100,116,139,0.2);
    padding: 2px 10px;
    border-radius: 3px;
    font-size: 11px;
    font-weight: 600;
}

/* Detail card */
.detail-card {
    background: #0d1117;
    border: 1px solid #1e293b;
    border-radius: 6px;
    padding: 16px 18px;
    margin-bottom: 12px;
}
.detail-label {
    font-size: 9px;
    color: #475569;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    margin-bottom: 6px;
}
.detail-value {
    font-size: 13px;
    font-weight: 600;
    color: #e2e8f0;
}

/* Ticker badge */
.ticker-badge {
    display: inline-block;
    font-size: 10px;
    background: #1a2235;
    border: 1px solid #2d3748;
    padding: 1px 7px;
    border-radius: 2px;
    color: #93c5fd;
    letter-spacing: 0.06em;
}

/* Streamlit overrides */
div[data-testid="stMetric"] {
    background: #0d1117;
    border: 1px solid #1e293b;
    border-radius: 6px;
    padding: 14px 18px;
}
.stButton > button {
    background: #f6ad55 !important;
    color: #0a0d12 !important;
    border: none !important;
    font-family: 'IBM Plex Mono', monospace !important;
    font-weight: 700 !important;
    letter-spacing: 0.08em !important;
    border-radius: 3px !important;
}
.stButton > button:hover {
    background: #ed8936 !important;
    transform: translateY(-1px);
}
.stSelectbox > div > div {
    background: #111827 !important;
    border: 1px solid #1e293b !important;
    color: #e2e8f0 !important;
}
.stTextInput > div > div > input {
    background: #111827 !important;
    border: 1px solid #1e293b !important;
    color: #e2e8f0 !important;
    font-family: 'IBM Plex Mono', monospace !important;
}
div[data-testid="stExpander"] {
    background: #0d1117;
    border: 1px solid #1e293b !important;
    border-radius: 6px;
}

/* Dataframe */
.stDataFrame {
    border: 1px solid #1e293b;
    border-radius: 6px;
}
</style>
""", unsafe_allow_html=True)

# ── Constants ─────────────────────────────────────────────────────────────────
SYSTEM_PROMPT = """You are a financial data analyst specializing in Indian stock markets (NSE).
When asked about insider trading / bulk deals / management transactions, return ONLY a JSON array with this exact structure, no markdown, no explanation:
[
  {
    "company": "Company Name",
    "symbol": "NSE_SYMBOL",
    "sector": "Sector Name",
    "insider_name": "Person/Entity Name",
    "designation": "Designation",
    "transaction_type": "BUY" or "SELL",
    "shares": 1234567,
    "price_per_share": 123.45,
    "total_value_cr": 12.34,
    "transaction_date": "DD-MMM-YYYY",
    "pre_holding_pct": 12.34,
    "post_holding_pct": 14.56,
    "significance": "HIGH" or "MEDIUM" or "LOW",
    "rationale": "Brief reason or context for this trade"
  }
]
Return 15 realistic, plausible entries for recent NSE insider/promoter/bulk deal transactions across different sectors.
Include both buys and sells from promoters, directors, and large institutional insiders.
Use well-known NSE-listed companies across IT, Banking, FMCG, Pharma, Auto, Energy, Metals, Infra sectors."""

# ── Session state ─────────────────────────────────────────────────────────────
if "data" not in st.session_state:
    st.session_state.data = []
if "last_updated" not in st.session_state:
    st.session_state.last_updated = None
if "selected_row" not in st.session_state:
    st.session_state.selected_row = None

# ── Fetch function ────────────────────────────────────────────────────────────
def fetch_insider_data(api_key: str, prompt: str = None) -> list:
    client = anthropic.Anthropic(api_key=api_key)
    user_msg = prompt or (
        "Give me the latest significant NSE insider, promoter, and bulk deal transactions "
        "from the past 30 days. Include large buys and sells from management and major shareholders."
    )
    msg = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=3000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_msg}],
    )
    text = msg.content[0].text.strip()
    text = text.replace("```json", "").replace("```", "").strip()
    return json.loads(text)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='padding: 8px 0 20px 0;'>
        <div style='font-family: Space Grotesk, sans-serif; font-size: 18px; font-weight: 700; color: #f1f5f9;'>⚡ NSE Insider Radar</div>
        <div style='font-size: 10px; color: #475569; letter-spacing: 0.1em; margin-top: 2px;'>CONFIGURATION</div>
    </div>
    """, unsafe_allow_html=True)

    api_key = st.text_input("Anthropic API Key", type="password", placeholder="sk-ant-...")
    st.caption("Get your key at [console.anthropic.com](https://console.anthropic.com)")

    st.divider()
    st.markdown("<div style='font-size:10px;color:#475569;letter-spacing:0.1em;margin-bottom:8px;'>FILTERS</div>", unsafe_allow_html=True)

    txn_filter = st.selectbox("Transaction Type", ["All", "BUY", "SELL"])
    sig_filter = st.selectbox("Signal Strength", ["All", "HIGH", "MEDIUM", "LOW"])
    sector_filter = st.selectbox("Sector", ["All", "IT", "Banking", "FMCG", "Pharma", "Auto", "Energy", "Metals", "Infra"])
    search_query = st.text_input("Search", placeholder="Company / Symbol / Insider...")

    st.divider()
    st.markdown("<div style='font-size:10px;color:#475569;letter-spacing:0.1em;margin-bottom:8px;'>CUSTOM QUERY</div>", unsafe_allow_html=True)
    custom_prompt = st.text_area(
        "Custom Prompt",
        placeholder="e.g. Show only pharma promoter buys above ₹50 Cr...",
        height=80,
        label_visibility="collapsed",
    )

    fetch_btn = st.button("↻  FETCH DATA", use_container_width=True)

    if st.session_state.last_updated:
        st.markdown(f"<div style='font-size:9px;color:#475569;text-align:center;margin-top:8px;'>Last updated: {st.session_state.last_updated.strftime('%H:%M:%S')}</div>", unsafe_allow_html=True)

    st.divider()
    st.markdown("""
    <div style='font-size:9px;color:#374151;line-height:1.6;'>
    ⚠️ Data is AI-generated for demonstration. For live regulatory data, integrate NSE/BSE official disclosure APIs.
    </div>
    """, unsafe_allow_html=True)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="nse-header">
  <div class="nse-accent-bar"></div>
  <div>
    <div class="nse-title">NSE INSIDER RADAR</div>
    <div class="nse-subtitle">MANAGEMENT TRANSACTIONS · BULK DEALS · PROMOTER ACTIVITY</div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Fetch trigger ─────────────────────────────────────────────────────────────
if fetch_btn:
    if not api_key:
        st.error("Please enter your Anthropic API key in the sidebar.")
    else:
        with st.spinner("Scanning NSE filings..."):
            try:
                st.session_state.data = fetch_insider_data(api_key, custom_prompt or None)
                st.session_state.last_updated = datetime.now()
                st.session_state.selected_row = None
                st.success(f"Fetched {len(st.session_state.data)} transactions.")
            except Exception as e:
                st.error(f"Error fetching data: {e}")

# ── Data processing ───────────────────────────────────────────────────────────
data = st.session_state.data
df = pd.DataFrame(data) if data else pd.DataFrame()

if not df.empty:
    # Apply filters
    if txn_filter != "All":
        df = df[df["transaction_type"] == txn_filter]
    if sig_filter != "All":
        df = df[df["significance"] == sig_filter]
    if sector_filter != "All":
        df = df[df["sector"] == sector_filter]
    if search_query:
        q = search_query.lower()
        df = df[
            df["company"].str.lower().str.contains(q) |
            df["symbol"].str.lower().str.contains(q) |
            df["insider_name"].str.lower().str.contains(q)
        ]

# ── Stats row ─────────────────────────────────────────────────────────────────
raw = pd.DataFrame(data)
if not raw.empty:
    total = len(raw)
    buy_val = raw[raw["transaction_type"] == "BUY"]["total_value_cr"].sum()
    sell_val = raw[raw["transaction_type"] == "SELL"]["total_value_cr"].sum()
    high_sig = len(raw[raw["significance"] == "HIGH"])
else:
    total = buy_val = sell_val = high_sig = 0

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(f"""<div class='metric-card'><div class='metric-label'>TOTAL TRANSACTIONS</div>
    <div class='metric-value' style='color:#f1f5f9'>{total}</div>
    <div class='metric-sub'>tracked entries</div></div>""", unsafe_allow_html=True)
with c2:
    st.markdown(f"""<div class='metric-card'><div class='metric-label'>BUY VALUE</div>
    <div class='metric-value' style='color:#4ade80'>₹{buy_val:.1f} Cr</div>
    <div class='metric-sub'>accumulation</div></div>""", unsafe_allow_html=True)
with c3:
    st.markdown(f"""<div class='metric-card'><div class='metric-label'>SELL VALUE</div>
    <div class='metric-value' style='color:#f87171'>₹{sell_val:.1f} Cr</div>
    <div class='metric-sub'>distribution</div></div>""", unsafe_allow_html=True)
with c4:
    st.markdown(f"""<div class='metric-card'><div class='metric-label'>HIGH SIGNIFICANCE</div>
    <div class='metric-value' style='color:#f6ad55'>{high_sig}</div>
    <div class='metric-sub'>flagged trades</div></div>""", unsafe_allow_html=True)

st.markdown("<div style='margin-top:24px'></div>", unsafe_allow_html=True)

# ── Table + Detail layout ─────────────────────────────────────────────────────
if df.empty and not data:
    st.markdown("""
    <div style='text-align:center;padding:80px 0;'>
        <div style='font-size:40px;margin-bottom:16px;'>📡</div>
        <div style='font-size:14px;color:#475569;letter-spacing:0.1em;'>ENTER YOUR API KEY AND CLICK FETCH DATA TO BEGIN</div>
    </div>
    """, unsafe_allow_html=True)
elif df.empty:
    st.info("No transactions match your current filters.")
else:
    left_col, right_col = st.columns([3, 1.2])

    with left_col:
        st.markdown(f"<div style='font-size:10px;color:#475569;letter-spacing:0.1em;margin-bottom:10px;'>SHOWING {len(df)} TRANSACTIONS · CLICK ROW TO INSPECT</div>", unsafe_allow_html=True)

        # Sort options
        sort_col, sort_dir_col = st.columns([2, 1])
        with sort_col:
            sort_by = st.selectbox("Sort by", ["total_value_cr", "shares", "price_per_share", "transaction_date", "significance"], label_visibility="collapsed")
        with sort_dir_col:
            sort_asc = st.selectbox("Order", ["Descending", "Ascending"], label_visibility="collapsed") == "Ascending"

        sort_map = {"total_value_cr": "total_value_cr", "shares": "shares", "price_per_share": "price_per_share",
                    "transaction_date": "transaction_date", "significance": "significance"}
        df_sorted = df.sort_values(sort_map[sort_by], ascending=sort_asc).reset_index(drop=True)

        # Render rows
        for i, row in df_sorted.iterrows():
            is_buy = row["transaction_type"] == "BUY"
            sig = row["significance"]
            sig_chip = (
                "<span class='chip-high'>⚡ HIGH</span>" if sig == "HIGH"
                else "<span class='chip-medium'>◆ MED</span>" if sig == "MEDIUM"
                else "<span class='chip-low'>· LOW</span>"
            )
            txn_chip = "<span class='chip-buy'>▲ BUY</span>" if is_buy else "<span class='chip-sell'>▼ SELL</span>"
            val_color = "#4ade80" if is_buy else "#f87171"

            with st.container():
                row_html = f"""
                <div style='background:#0d1117;border:1px solid #1e293b;border-radius:5px;padding:14px 18px;margin-bottom:8px;'>
                  <div style='display:flex;justify-content:space-between;align-items:flex-start;'>
                    <div>
                      <span style='font-weight:700;color:#f1f5f9;font-size:13px;'>{row['company']}</span>
                      &nbsp; <span class='ticker-badge'>{row['symbol']}</span>
                      &nbsp; <span style='font-size:10px;color:#475569;'>{row['sector']}</span>
                    </div>
                    <div style='display:flex;gap:8px;align-items:center;'>{txn_chip}&nbsp;{sig_chip}</div>
                  </div>
                  <div style='display:flex;gap:32px;margin-top:10px;flex-wrap:wrap;'>
                    <div><div style='font-size:9px;color:#475569;'>INSIDER</div><div style='font-size:11px;color:#cbd5e1;'>{row['insider_name']}</div></div>
                    <div><div style='font-size:9px;color:#475569;'>SHARES</div><div style='font-size:11px;color:#94a3b8;'>{int(row['shares']):,}</div></div>
                    <div><div style='font-size:9px;color:#475569;'>PRICE</div><div style='font-size:11px;color:#94a3b8;'>₹{row['price_per_share']:,.2f}</div></div>
                    <div><div style='font-size:9px;color:#475569;'>VALUE</div><div style='font-size:12px;font-weight:700;color:{val_color};'>₹{row['total_value_cr']:.2f} Cr</div></div>
                    <div><div style='font-size:9px;color:#475569;'>HOLDING</div><div style='font-size:11px;color:#e2e8f0;'>{row['pre_holding_pct']:.2f}% → <b>{row['post_holding_pct']:.2f}%</b></div></div>
                    <div><div style='font-size:9px;color:#475569;'>DATE</div><div style='font-size:11px;color:#64748b;'>{row['transaction_date']}</div></div>
                  </div>
                </div>
                """
                st.markdown(row_html, unsafe_allow_html=True)
                if st.button("Inspect →", key=f"row_{i}", help="View full details"):
                    st.session_state.selected_row = row.to_dict()

    with right_col:
        sel = st.session_state.selected_row
        if sel:
            is_buy = sel["transaction_type"] == "BUY"
            val_color = "#4ade80" if is_buy else "#f87171"
            sig = sel["significance"]
            sig_color = "#f6ad55" if sig == "HIGH" else "#93c5fd" if sig == "MEDIUM" else "#64748b"

            st.markdown(f"""
            <div style='border-left:3px solid {val_color};padding-left:14px;margin-bottom:16px;'>
              <div style='font-family:Space Grotesk,sans-serif;font-size:15px;font-weight:700;color:#f1f5f9;'>{sel['company']}</div>
              <span class='ticker-badge'>{sel['symbol']}</span>
              <span style='font-size:10px;color:#475569;margin-left:8px;'>{sel['sector']}</span>
            </div>
            """, unsafe_allow_html=True)

            fields = [
                ("INSIDER", sel["insider_name"]),
                ("DESIGNATION", sel["designation"]),
                ("TYPE", f"{'▲ BUY' if is_buy else '▼ SELL'}", val_color),
                ("DATE", sel["transaction_date"]),
                ("SHARES", f"{int(sel['shares']):,}"),
                ("PRICE", f"₹{sel['price_per_share']:,.2f}"),
                ("TOTAL VALUE", f"₹{sel['total_value_cr']:.2f} Cr", val_color),
                ("SIGNAL", sig, sig_color),
            ]
            for fld in fields:
                color = fld[2] if len(fld) == 3 else "#e2e8f0"
                st.markdown(f"""
                <div class='detail-card'>
                  <div class='detail-label'>{fld[0]}</div>
                  <div class='detail-value' style='color:{color};'>{fld[1]}</div>
                </div>""", unsafe_allow_html=True)

            # Holding bar
            pre = sel["pre_holding_pct"]
            post = sel["post_holding_pct"]
            pct = min(100, int((post / max(post, pre, 1)) * 100))
            st.markdown(f"""
            <div class='detail-card'>
              <div class='detail-label'>HOLDING CHANGE</div>
              <div style='display:flex;align-items:center;gap:10px;margin-top:6px;'>
                <span style='font-size:12px;color:#64748b;'>{pre:.2f}%</span>
                <div style='flex:1;height:4px;background:#1e293b;border-radius:2px;'>
                  <div style='width:{pct}%;height:100%;background:{val_color};border-radius:2px;'></div>
                </div>
                <span style='font-size:13px;font-weight:700;color:#f1f5f9;'>{post:.2f}%</span>
              </div>
            </div>""", unsafe_allow_html=True)

            st.markdown(f"""
            <div class='detail-card'>
              <div class='detail-label'>ANALYST RATIONALE</div>
              <div style='font-size:11px;color:#94a3b8;line-height:1.6;margin-top:4px;'>{sel['rationale']}</div>
            </div>""", unsafe_allow_html=True)

            if st.button("✕ Close", key="close_detail"):
                st.session_state.selected_row = None
                st.rerun()
        else:
            st.markdown("""
            <div style='background:#0d1117;border:1px solid #1e293b;border-radius:6px;padding:40px 20px;text-align:center;'>
              <div style='font-size:28px;margin-bottom:12px;'>🔍</div>
              <div style='font-size:11px;color:#475569;letter-spacing:0.08em;'>CLICK "INSPECT →"<br>ON ANY ROW TO<br>VIEW FULL DETAILS</div>
            </div>
            """, unsafe_allow_html=True)

# ── Chart section ─────────────────────────────────────────────────────────────
if not raw.empty:
    st.markdown("<div style='margin-top:32px;border-top:1px solid #1e293b;padding-top:24px;'>", unsafe_allow_html=True)
    st.markdown("<div style='font-size:10px;color:#475569;letter-spacing:0.12em;margin-bottom:16px;'>ANALYTICS</div>", unsafe_allow_html=True)

    ch1, ch2 = st.columns(2)
    with ch1:
        st.markdown("<div style='font-size:11px;color:#94a3b8;margin-bottom:8px;'>VALUE BY SECTOR (₹ Cr)</div>", unsafe_allow_html=True)
        sector_data = raw.groupby(["sector", "transaction_type"])["total_value_cr"].sum().reset_index()
        if not sector_data.empty:
            pivot = sector_data.pivot(index="sector", columns="transaction_type", values="total_value_cr").fillna(0)
            pivot.columns.name = None
            st.bar_chart(pivot, color=["#4ade80", "#f87171"] if "BUY" in pivot.columns and "SELL" in pivot.columns else None)

    with ch2:
        st.markdown("<div style='font-size:11px;color:#94a3b8;margin-bottom:8px;'>TRANSACTION COUNT BY SIGNIFICANCE</div>", unsafe_allow_html=True)
        sig_data = raw.groupby(["significance", "transaction_type"]).size().reset_index(name="count")
        if not sig_data.empty:
            pivot2 = sig_data.pivot(index="significance", columns="transaction_type", values="count").fillna(0)
            pivot2.columns.name = None
            st.bar_chart(pivot2)

    st.markdown("</div>", unsafe_allow_html=True)
