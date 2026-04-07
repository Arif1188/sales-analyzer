import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import json
import io

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Sales Data Analyzer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    .main { background: #0f1117; }

    /* Header */
    .hero-header {
        background: linear-gradient(135deg, #1a1f2e 0%, #16213e 50%, #0f3460 100%);
        border: 1px solid #2d3561;
        border-radius: 16px;
        padding: 32px 40px;
        margin-bottom: 28px;
        position: relative;
        overflow: hidden;
    }
    .hero-header::before {
        content: '';
        position: absolute;
        top: -50%;
        right: -10%;
        width: 400px;
        height: 400px;
        background: radial-gradient(circle, rgba(99,179,237,0.08) 0%, transparent 70%);
        border-radius: 50%;
    }
    .hero-title {
        font-size: 2rem;
        font-weight: 700;
        color: #e2e8f0;
        margin: 0 0 8px 0;
    }
    .hero-sub {
        color: #94a3b8;
        font-size: 1rem;
        margin: 0;
    }
    .hero-badge {
        display: inline-block;
        background: rgba(99,179,237,0.15);
        color: #63b3ed;
        border: 1px solid rgba(99,179,237,0.3);
        border-radius: 20px;
        padding: 4px 14px;
        font-size: 0.75rem;
        font-weight: 600;
        margin-bottom: 12px;
        letter-spacing: 0.05em;
        text-transform: uppercase;
    }

    /* Metric cards */
    .metric-grid {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 16px;
        margin-bottom: 24px;
    }
    .metric-card {
        background: linear-gradient(145deg, #1e2736, #1a2130);
        border: 1px solid #2a3550;
        border-radius: 12px;
        padding: 20px;
        position: relative;
        overflow: hidden;
    }
    .metric-card::after {
        content: '';
        position: absolute;
        bottom: 0; left: 0; right: 0;
        height: 3px;
        border-radius: 0 0 12px 12px;
    }
    .metric-card.blue::after  { background: linear-gradient(90deg, #3b82f6, #60a5fa); }
    .metric-card.green::after { background: linear-gradient(90deg, #10b981, #34d399); }
    .metric-card.purple::after{ background: linear-gradient(90deg, #8b5cf6, #a78bfa); }
    .metric-card.amber::after { background: linear-gradient(90deg, #f59e0b, #fbbf24); }

    .metric-icon { font-size: 1.5rem; margin-bottom: 8px; }
    .metric-label { color: #64748b; font-size: 0.78rem; font-weight: 500; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 4px; }
    .metric-value { color: #e2e8f0; font-size: 1.6rem; font-weight: 700; }
    .metric-delta { font-size: 0.75rem; margin-top: 4px; }
    .metric-delta.pos { color: #10b981; }
    .metric-delta.neg { color: #ef4444; }

    /* Section headers */
    .section-header {
        display: flex; align-items: center; gap: 10px;
        margin: 28px 0 16px 0;
    }
    .section-dot {
        width: 10px; height: 10px; border-radius: 50%;
        background: linear-gradient(135deg, #3b82f6, #8b5cf6);
        flex-shrink: 0;
    }
    .section-title {
        color: #cbd5e1; font-size: 1rem; font-weight: 600;
        text-transform: uppercase; letter-spacing: 0.05em;
    }

    /* Chat area */
    .chat-container {
        background: #1a2130;
        border: 1px solid #2a3550;
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 20px;
    }
    .chat-msg-user {
        background: linear-gradient(135deg, #1e3a5f, #1a3050);
        border: 1px solid #2d5a8e;
        border-radius: 12px 12px 2px 12px;
        padding: 12px 16px;
        color: #bfdbfe;
        margin: 8px 0 8px auto;
        max-width: 75%;
        font-size: 0.9rem;
    }
    .chat-msg-ai {
        background: linear-gradient(135deg, #1e2736, #1a2240);
        border: 1px solid #2a3550;
        border-radius: 2px 12px 12px 12px;
        padding: 12px 16px;
        color: #cbd5e1;
        margin: 8px auto 8px 0;
        max-width: 85%;
        font-size: 0.9rem;
        line-height: 1.6;
    }
    .chat-label {
        font-size: 0.7rem; font-weight: 600; text-transform: uppercase;
        letter-spacing: 0.08em; margin-bottom: 4px;
    }
    .chat-label.user { color: #60a5fa; text-align: right; }
    .chat-label.ai   { color: #a78bfa; }

    /* Sidebar */
    .sidebar-card {
        background: #1e2736;
        border: 1px solid #2a3550;
        border-radius: 10px;
        padding: 14px;
        margin-bottom: 12px;
        font-size: 0.85rem;
        color: #94a3b8;
    }
    .sidebar-card strong { color: #cbd5e1; }

    /* Stacked bar / chart panels */
    .chart-panel {
        background: #1a2130;
        border: 1px solid #2a3550;
        border-radius: 12px;
        padding: 20px;
    }

    /* Override Streamlit defaults */
    div[data-testid="stDataFrameContainer"] {
        background: #1a2130 !important;
        border: 1px solid #2a3550 !important;
        border-radius: 12px !important;
    }
    .stTextInput > div > div > input {
        background: #1e2736 !important;
        border: 1px solid #2a3550 !important;
        color: #e2e8f0 !important;
        border-radius: 10px !important;
    }
    .stButton > button {
        background: linear-gradient(135deg, #3b82f6, #6366f1) !important;
        color: white !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        padding: 8px 24px !important;
        transition: all 0.2s !important;
    }
    .stButton > button:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 8px 20px rgba(99,102,241,0.4) !important;
    }
    div[data-testid="stSelectbox"] > div {
        background: #1e2736 !important;
        border: 1px solid #2a3550 !important;
        border-radius: 10px !important;
        color: #e2e8f0 !important;
    }
    .stFileUploader {
        background: #1a2130 !important;
        border: 2px dashed #2a3550 !important;
        border-radius: 12px !important;
    }
    h1,h2,h3 { color: #e2e8f0 !important; }
    p, li, label { color: #94a3b8 !important; }
</style>
""", unsafe_allow_html=True)

# ── Helpers ────────────────────────────────────────────────────────────────────
ANTHROPIC_API_URL = "https://api.anthropic.com/v1/messages"

def ask_claude(question: str, df_summary: str, api_key: str) -> str:
    """Send question + data summary to Claude and return the answer."""
    system = (
        "You are an expert data analyst. The user has uploaded a car sales dataset. "
        "Answer concisely and clearly. Use bullet points or short paragraphs. "
        "When numbers are involved, format them nicely (e.g., $1,234,567 or 1.2K). "
        "Do NOT use markdown code blocks. Just plain readable text."
    )
    user_msg = f"""Here is a summary of the sales dataset:

{df_summary}

User question: {question}"""

    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    body = {
        "model": "claude-sonnet-4-20250514",
        "max_tokens": 1000,
        "system": system,
        "messages": [{"role": "user", "content": user_msg}],
    }
    try:
        resp = requests.post(ANTHROPIC_API_URL, headers=headers, json=body, timeout=30)
        data = resp.json()
        if resp.status_code != 200:
            return f"⚠️ API Error {resp.status_code}: {data.get('error', {}).get('message', str(data))}"
        return data["content"][0]["text"]
    except Exception as e:
        return f"⚠️ Request failed: {e}"


def build_summary(df: pd.DataFrame) -> str:
    """Build a compact text summary of the dataframe for the AI prompt."""
    lines = []
    lines.append(f"Total records: {len(df):,}")
    lines.append(f"Columns: {list(df.columns)}")

    if "price_usd" in df.columns:
        lines.append(f"Price range: ${df['price_usd'].min():,.0f} – ${df['price_usd'].max():,.0f}")
        lines.append(f"Avg price: ${df['price_usd'].mean():,.0f}")
        lines.append(f"Total revenue: ${df['price_usd'].sum():,.0f}")

    if "brand" in df.columns:
        top_brands = df["brand"].value_counts().head(10).to_dict()
        lines.append(f"Top brands (by sales count): {top_brands}")

    if "state" in df.columns:
        top_states = df["state"].value_counts().head(10).to_dict()
        lines.append(f"Top states: {top_states}")

    if "fuel_type" in df.columns:
        lines.append(f"Fuel types: {df['fuel_type'].value_counts().to_dict()}")

    if "body_type" in df.columns:
        lines.append(f"Body types: {df['body_type'].value_counts().to_dict()}")

    if "segment" in df.columns:
        lines.append(f"Segments: {df['segment'].value_counts().to_dict()}")

    if "sale_date" in df.columns:
        try:
            df["sale_date"] = pd.to_datetime(df["sale_date"])
            lines.append(f"Date range: {df['sale_date'].min().date()} to {df['sale_date'].max().date()}")
        except Exception:
            pass

    if "brand" in df.columns and "price_usd" in df.columns:
        avg_by_brand = df.groupby("brand")["price_usd"].mean().sort_values(ascending=False).head(10).to_dict()
        lines.append(f"Avg price by brand (top 10): { {k: f'${v:,.0f}' for k,v in avg_by_brand.items()} }")

    return "\n".join(lines)


def load_df(file) -> pd.DataFrame:
    name = file.name.lower()
    if name.endswith(".csv"):
        return pd.read_csv(file)
    return pd.read_excel(file)


CHART_COLORS = [
    "#3b82f6","#6366f1","#8b5cf6","#10b981","#f59e0b",
    "#ef4444","#06b6d4","#ec4899","#84cc16","#f97316",
]

PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(26,33,48,0.6)",
    font=dict(family="Inter", color="#94a3b8", size=12),
    margin=dict(l=40, r=20, t=40, b=40),
    xaxis=dict(gridcolor="#1e2a3a", showgrid=True, zeroline=False),
    yaxis=dict(gridcolor="#1e2a3a", showgrid=True, zeroline=False),
    legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor="rgba(0,0,0,0)"),
)

# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("### ⚙️ Configuration")

    _secret_key = st.secrets.get("ANTHROPIC_API_KEY", "") if hasattr(st, "secrets") else ""
    if _secret_key:
        api_key = _secret_key
        st.success("✅ API key loaded from secrets")
    else:
        api_key = st.text_input("🔑 Anthropic API Key", type="password",
                                placeholder="sk-ant-api03-...",
                                help="Required to use the AI Q&A feature.")

    st.markdown("---")
    st.markdown("### 📂 Upload Data")
    uploaded = st.file_uploader("CSV or Excel file", type=["csv", "xlsx", "xls"],
                                 help="Upload your sales dataset here.")

    st.markdown("---")
    st.markdown("""
    <div class='sidebar-card'>
        <strong>💡 Sample Questions</strong><br><br>
        • Which brand has the highest average price?<br>
        • What is the most popular fuel type?<br>
        • Which state has the most sales?<br>
        • Show me the top 5 best-selling models.<br>
        • What percentage of cars are electric?<br>
        • Compare SUV vs Sedan average price.
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class='sidebar-card'>
        <strong>📌 About</strong><br><br>
        AI-powered sales analytics agent.<br>
        Ask any question in natural language and get instant insights from your data.
    </div>
    """, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# LOAD DATA  (uploaded file  OR  bundled sample)
# ══════════════════════════════════════════════════════════════════════════════
df = None

if uploaded:
    try:
        df = load_df(uploaded)
        data_source = f"📁 {uploaded.name}"
    except Exception as e:
        st.error(f"Could not read file: {e}")
else:
    try:
        df = pd.read_csv("car_sales_dataset.csv")
        data_source = "📦 Sample: car_sales_dataset.csv"
    except FileNotFoundError:
        df = None
        data_source = ""

# ══════════════════════════════════════════════════════════════════════════════
# HEADER
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<div class="hero-header">
    <div class="hero-badge">AI-Powered Analytics</div>
    <div class="hero-title">📊 Sales Data Analyzer</div>
    <p class="hero-sub">Upload your CSV/Excel sales data and ask anything in plain English — get instant insights, charts, and statistics.</p>
</div>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# NO DATA STATE
# ══════════════════════════════════════════════════════════════════════════════
if df is None:
    st.info("👈 Please upload a CSV or Excel file using the sidebar to get started.")
    st.stop()

# Ensure sale_date is parsed
if "sale_date" in df.columns:
    df["sale_date"] = pd.to_datetime(df["sale_date"], errors="coerce")

# ══════════════════════════════════════════════════════════════════════════════
# KPI METRICS
# ══════════════════════════════════════════════════════════════════════════════
total_sales   = len(df)
total_revenue = df["price_usd"].sum() if "price_usd" in df.columns else 0
avg_price     = df["price_usd"].mean() if "price_usd" in df.columns else 0
n_brands      = df["brand"].nunique() if "brand" in df.columns else 0

st.markdown(f"<p style='color:#64748b;font-size:0.8rem;margin-bottom:12px;'>Data source: {data_source} &nbsp;|&nbsp; {total_sales:,} records loaded</p>", unsafe_allow_html=True)

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(f"""
    <div class="metric-card blue">
        <div class="metric-icon">🛒</div>
        <div class="metric-label">Total Sales</div>
        <div class="metric-value">{total_sales:,}</div>
        <div class="metric-delta pos">↑ All records</div>
    </div>""", unsafe_allow_html=True)
with c2:
    st.markdown(f"""
    <div class="metric-card green">
        <div class="metric-icon">💰</div>
        <div class="metric-label">Total Revenue</div>
        <div class="metric-value">${total_revenue/1e6:.1f}M</div>
        <div class="metric-delta pos">↑ Cumulative</div>
    </div>""", unsafe_allow_html=True)
with c3:
    st.markdown(f"""
    <div class="metric-card purple">
        <div class="metric-icon">📈</div>
        <div class="metric-label">Avg Price</div>
        <div class="metric-value">${avg_price:,.0f}</div>
        <div class="metric-delta pos">Per vehicle</div>
    </div>""", unsafe_allow_html=True)
with c4:
    st.markdown(f"""
    <div class="metric-card amber">
        <div class="metric-icon">🏷️</div>
        <div class="metric-label">Brands</div>
        <div class="metric-value">{n_brands}</div>
        <div class="metric-delta pos">Unique brands</div>
    </div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# TABS
# ══════════════════════════════════════════════════════════════════════════════
tab1, tab2, tab3, tab4 = st.tabs(["🤖 AI Q&A", "📊 Charts", "📋 Data Table", "🗺️ Regional"])

# ─── TAB 1 : AI Q&A ──────────────────────────────────────────────────────────
with tab1:
    st.markdown('<div class="section-header"><div class="section-dot"></div><div class="section-title">Ask Anything About Your Data</div></div>', unsafe_allow_html=True)

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    # Display chat history
    if st.session_state.chat_history:
        for msg in st.session_state.chat_history:
            if msg["role"] == "user":
                st.markdown(f"""
                <div style="text-align:right">
                    <div class="chat-label user">You</div>
                    <div class="chat-msg-user">{msg['content']}</div>
                </div>""", unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div>
                    <div class="chat-label ai">🤖 AI Analyst</div>
                    <div class="chat-msg-ai">{msg['content']}</div>
                </div>""", unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="text-align:center;padding:40px;color:#4a5568;">
            <div style="font-size:3rem;margin-bottom:12px;">🤖</div>
            <div style="color:#64748b;font-size:0.95rem;">Ask a question below to start analyzing your data with AI</div>
        </div>""", unsafe_allow_html=True)

    col_q, col_btn = st.columns([5, 1])
    with col_q:
        question = st.text_input("Your question", placeholder="e.g. Which brand has the highest average price?",
                                  label_visibility="collapsed", key="question_input")
    with col_btn:
        ask_btn = st.button("Ask ✦", use_container_width=True)

    if ask_btn and question.strip():
        if not api_key:
            st.warning("⚠️ Please enter your Anthropic API key in the sidebar to use AI Q&A.")
        else:
            st.session_state.chat_history.append({"role": "user", "content": question})
            summary = build_summary(df)
            with st.spinner("🤔 Analyzing..."):
                answer = ask_claude(question, summary, api_key)
            st.session_state.chat_history.append({"role": "assistant", "content": answer})
            st.rerun()

    if st.session_state.chat_history:
        if st.button("🗑️ Clear Chat"):
            st.session_state.chat_history = []
            st.rerun()

# ─── TAB 2 : CHARTS ──────────────────────────────────────────────────────────
with tab2:
    col_left, col_right = st.columns(2)

    # Top Brands by Sales Count
    with col_left:
        st.markdown('<div class="section-header"><div class="section-dot"></div><div class="section-title">Top Brands by Sales</div></div>', unsafe_allow_html=True)
        if "brand" in df.columns:
            brand_counts = df["brand"].value_counts().head(10).reset_index()
            brand_counts.columns = ["Brand", "Sales"]
            fig = px.bar(brand_counts, x="Sales", y="Brand", orientation="h",
                         color="Brand", color_discrete_sequence=CHART_COLORS,
                         template="plotly_dark")
            fig.update_layout(**PLOTLY_LAYOUT, height=350, showlegend=False)
            fig.update_traces(marker_line_width=0)
            st.plotly_chart(fig, width='stretch')

    # Avg Price by Brand
    with col_right:
        st.markdown('<div class="section-header"><div class="section-dot"></div><div class="section-title">Avg Price by Brand (Top 10)</div></div>', unsafe_allow_html=True)
        if "brand" in df.columns and "price_usd" in df.columns:
            avg_brand = df.groupby("brand")["price_usd"].mean().sort_values(ascending=False).head(10).reset_index()
            avg_brand.columns = ["Brand", "Avg Price"]
            fig2 = px.bar(avg_brand, x="Brand", y="Avg Price",
                          color="Brand", color_discrete_sequence=CHART_COLORS,
                          template="plotly_dark")
            fig2.update_layout(**PLOTLY_LAYOUT, height=350, showlegend=False)
            fig2.update_traces(marker_line_width=0)
            st.plotly_chart(fig2, width='stretch')

    col3, col4 = st.columns(2)

    # Fuel Type Distribution
    with col3:
        st.markdown('<div class="section-header"><div class="section-dot"></div><div class="section-title">Fuel Type Distribution</div></div>', unsafe_allow_html=True)
        if "fuel_type" in df.columns:
            fuel = df["fuel_type"].value_counts().reset_index()
            fuel.columns = ["Fuel Type", "Count"]
            fig3 = px.pie(fuel, names="Fuel Type", values="Count",
                          color_discrete_sequence=CHART_COLORS, hole=0.4,
                          template="plotly_dark")
            fig3.update_layout(**PLOTLY_LAYOUT, height=320)
            fig3.update_traces(textfont_size=12, marker=dict(line=dict(color="#0f1117", width=2)))
            st.plotly_chart(fig3, width='stretch')

    # Body Type
    with col4:
        st.markdown('<div class="section-header"><div class="section-dot"></div><div class="section-title">Body Type Breakdown</div></div>', unsafe_allow_html=True)
        if "body_type" in df.columns:
            body = df["body_type"].value_counts().reset_index()
            body.columns = ["Body Type", "Count"]
            fig4 = px.bar(body, x="Body Type", y="Count",
                          color="Body Type", color_discrete_sequence=CHART_COLORS,
                          template="plotly_dark")
            fig4.update_layout(**PLOTLY_LAYOUT, height=320, showlegend=False)
            fig4.update_traces(marker_line_width=0)
            st.plotly_chart(fig4, width='stretch')

    # Sales over Time
    if "sale_date" in df.columns and df["sale_date"].notna().any():
        st.markdown('<div class="section-header"><div class="section-dot"></div><div class="section-title">Sales Over Time</div></div>', unsafe_allow_html=True)
        monthly = df.set_index("sale_date").resample("ME").size().reset_index()
        monthly.columns = ["Month", "Sales"]
        fig5 = px.area(monthly, x="Month", y="Sales",
                       color_discrete_sequence=["#3b82f6"],
                       template="plotly_dark", line_shape="spline")
        fig5.update_layout(**PLOTLY_LAYOUT, height=300)
        fig5.update_traces(fill="tozeroy",
                           fillcolor="rgba(59,130,246,0.15)",
                           line=dict(width=2))
        st.plotly_chart(fig5, width='stretch')

    # Price Segment Distribution
    if "price_segment" in df.columns:
        st.markdown('<div class="section-header"><div class="section-dot"></div><div class="section-title">Price Segment Mix</div></div>', unsafe_allow_html=True)
        seg = df["price_segment"].value_counts().reset_index()
        seg.columns = ["Segment", "Count"]
        fig6 = px.bar(seg, x="Segment", y="Count",
                      color="Segment", color_discrete_sequence=CHART_COLORS,
                      template="plotly_dark")
        fig6.update_layout(**PLOTLY_LAYOUT, height=300, showlegend=False)
        st.plotly_chart(fig6, width='stretch')

# ─── TAB 3 : DATA TABLE ──────────────────────────────────────────────────────
with tab3:
    st.markdown('<div class="section-header"><div class="section-dot"></div><div class="section-title">Raw Data Explorer</div></div>', unsafe_allow_html=True)

    # Filters row
    f1, f2, f3 = st.columns(3)
    with f1:
        if "brand" in df.columns:
            brands = ["All"] + sorted(df["brand"].dropna().unique().tolist())
            sel_brand = st.selectbox("Filter by Brand", brands)
    with f2:
        if "fuel_type" in df.columns:
            fuels = ["All"] + sorted(df["fuel_type"].dropna().unique().tolist())
            sel_fuel = st.selectbox("Filter by Fuel", fuels)
    with f3:
        if "body_type" in df.columns:
            bodies = ["All"] + sorted(df["body_type"].dropna().unique().tolist())
            sel_body = st.selectbox("Filter by Body Type", bodies)

    filtered = df.copy()
    if "brand" in df.columns and sel_brand != "All":
        filtered = filtered[filtered["brand"] == sel_brand]
    if "fuel_type" in df.columns and sel_fuel != "All":
        filtered = filtered[filtered["fuel_type"] == sel_fuel]
    if "body_type" in df.columns and sel_body != "All":
        filtered = filtered[filtered["body_type"] == sel_body]

    st.caption(f"Showing {len(filtered):,} of {len(df):,} records")
    st.dataframe(filtered, width='stretch', height=450)

    # Download
    csv_bytes = filtered.to_csv(index=False).encode()
    st.download_button("⬇️ Download Filtered CSV", csv_bytes,
                       file_name="filtered_sales.csv", mime="text/csv")

# ─── TAB 4 : REGIONAL ────────────────────────────────────────────────────────
with tab4:
    st.markdown('<div class="section-header"><div class="section-dot"></div><div class="section-title">Regional Analysis</div></div>', unsafe_allow_html=True)

    if "state" in df.columns:
        reg1, reg2 = st.columns(2)

        with reg1:
            st.markdown("**Sales Volume by State**")
            state_sales = df["state"].value_counts().reset_index()
            state_sales.columns = ["State", "Sales"]
            fig_r1 = px.bar(state_sales.head(15), x="Sales", y="State",
                            orientation="h", color="Sales",
                            color_continuous_scale=["#1e3a5f","#3b82f6","#60a5fa"],
                            template="plotly_dark")
            fig_r1.update_layout(**PLOTLY_LAYOUT, height=450, showlegend=False,
                                 coloraxis_showscale=False)
            st.plotly_chart(fig_r1, width='stretch')

        with reg2:
            st.markdown("**Avg Revenue by State**")
            if "price_usd" in df.columns:
                state_rev = df.groupby("state")["price_usd"].mean().sort_values(ascending=False).head(15).reset_index()
                state_rev.columns = ["State", "Avg Revenue"]
                fig_r2 = px.bar(state_rev, x="Avg Revenue", y="State",
                                orientation="h", color="Avg Revenue",
                                color_continuous_scale=["#14532d","#10b981","#6ee7b7"],
                                template="plotly_dark")
                fig_r2.update_layout(**PLOTLY_LAYOUT, height=450, showlegend=False,
                                     coloraxis_showscale=False)
                st.plotly_chart(fig_r2, width='stretch')

        # Heatmap: brand × state
        if "brand" in df.columns:
            st.markdown("**Brand Popularity Heatmap by State (Top 8 Brands × Top 10 States)**")
            top_brands = df["brand"].value_counts().head(8).index.tolist()
            top_states = df["state"].value_counts().head(10).index.tolist()
            heat_df = df[df["brand"].isin(top_brands) & df["state"].isin(top_states)]
            pivot = heat_df.pivot_table(index="brand", columns="state",
                                        values="sale_id" if "sale_id" in df.columns else "price_usd",
                                        aggfunc="count", fill_value=0)
            fig_h = go.Figure(data=go.Heatmap(
                z=pivot.values,
                x=pivot.columns.tolist(),
                y=pivot.index.tolist(),
                colorscale=[[0,"#0f1a2e"],[0.5,"#1e40af"],[1,"#60a5fa"]],
                showscale=True,
            ))
            fig_h.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(26,33,48,0.6)",
                font=dict(family="Inter", color="#94a3b8", size=11),
                margin=dict(l=100, r=20, t=20, b=80),
                height=340,
            )
            st.plotly_chart(fig_h, width='stretch')
    else:
        st.info("No 'state' column found in the dataset for regional analysis.")

# ── Footer ─────────────────────────────────────────────────────────────────────
st.markdown("""
<hr style="border-color:#1e2a3a;margin-top:40px;">
<p style="text-align:center;color:#374151;font-size:0.78rem;padding:8px 0;">
    📊 Sales Data Analyzer Agent &nbsp;|&nbsp; Powered by Claude AI &amp; Streamlit
</p>
""", unsafe_allow_html=True)
