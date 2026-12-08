
import streamlit as st
import pandas as pd
import plotly.express as px

# Page configuration
st.set_page_config(
    page_title="MarketLens",
    page_icon=":material/insights:",
    layout="wide"
)

# Institutional terminal visual system — presentation only
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600&display=swap');
/* Visual styling only: the same dark violet look as the MarketLens dashboard. */
:root {
  color-scheme: dark;
  --bg:#08090F; --surface:#10121B; --surface-2:#151826; --line:#23273A; --line-strong:#353A52;
  --text:#EEEDF7; --muted:#A6A9C0; --subtle:#8084A0;
  --violet:#9B8AFB; --teal:#48D5C0; --amber:#E9B976;
  --radius:16px; --ui:'Inter',system-ui,sans-serif; --mono:'JetBrains Mono',ui-monospace,monospace;
}
.stApp {
  background:
    radial-gradient(1100px 520px at 78% -12%, rgba(155,138,251,.16), transparent 62%),
    radial-gradient(800px 420px at 8% 4%, rgba(72,213,192,.08), transparent 60%),
    var(--bg);
  color:var(--text); font-family:var(--ui);
}
.stApp, .stApp p, .stApp label, .stApp li, .stApp span, .stApp input, .stApp button {font-family:var(--ui);}
[data-testid="stIconMaterial"], .material-symbols-rounded {font-family:'Material Symbols Rounded'!important;}
[data-testid="stHeader"] {background:transparent; height:2.25rem;}
[data-testid="stDecoration"], [data-testid="stToolbar"] {display:none;}
.block-container {max-width:1480px; padding:2.2rem 2.8rem 4rem;}
::selection {background:rgba(155,138,251,.35);}

/* Sidebar */
[data-testid="stSidebar"] {background:rgba(14,16,25,.92); border-right:1px solid var(--line); min-width:232px!important; max-width:232px!important;}
[data-testid="stSidebarUserContent"] {padding:1.6rem .9rem!important;}
.brand {display:flex; align-items:center; gap:.65rem; padding:0 .35rem 1.2rem; border-bottom:1px solid var(--line); margin-bottom:1.2rem;}
.brand-mark {width:34px; height:34px; border-radius:10px; display:grid; place-items:center; flex-shrink:0;
  background:conic-gradient(from 210deg, var(--violet), var(--teal), var(--violet)); box-shadow:0 0 24px rgba(155,138,251,.35);}
.brand-mark::after {content:""; width:12px; height:12px; border-radius:50%; background:var(--bg);}
.brand-name {font:800 1.02rem var(--ui); letter-spacing:-.02em; color:var(--text); line-height:1.1;}
.brand-sub {font:500 .62rem var(--mono); letter-spacing:.08em; color:var(--subtle); margin-top:.2rem;}
.nav-title {font:600 .62rem var(--mono); letter-spacing:.16em; color:var(--subtle); margin:0 .4rem .55rem;}
[data-testid="stSidebar"] [role="radiogroup"] {gap:.2rem;}
[data-testid="stSidebar"] [role="radiogroup"] label {position:relative; width:100%; min-height:40px; padding:.45rem .8rem; margin:0; border:1px solid transparent; border-radius:11px; transition:background .18s, transform .18s;}
[data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div:first-child:not([data-testid]) {display:none!important;}
[data-testid="stSidebar"] [role="radiogroup"] label p {font-size:.86rem; font-weight:550; color:var(--muted); white-space:nowrap;}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {background:var(--surface-2); transform:translateX(2px);}
[data-testid="stSidebar"] [role="radiogroup"] label[data-selected="true"] {background:linear-gradient(90deg, rgba(155,138,251,.20), rgba(155,138,251,.04)); border-color:rgba(155,138,251,.35);}
[data-testid="stSidebar"] [role="radiogroup"] label[data-selected="true"] p {color:#F1EDFF;}
[data-testid="stSidebar"] [role="radiogroup"] label[data-selected="true"]::before {content:""; position:absolute; left:-1px; top:22%; bottom:22%; width:3px; border-radius:3px; background:linear-gradient(var(--violet), var(--teal)); box-shadow:0 0 12px var(--violet);}
.side-foot {border-top:1px solid var(--line); padding:1rem .4rem 0; margin-top:1.2rem; font:500 .6rem/1.8 var(--mono); color:var(--subtle); letter-spacing:.06em;}

/* Page header */
.hero {animation:rise .55s cubic-bezier(.2,.7,.2,1) both; margin-bottom:1.3rem;}
.kicker {display:inline-flex; align-items:center; gap:.55rem; font:600 .66rem var(--mono); letter-spacing:.16em; color:var(--violet);
  padding:.32rem .7rem; border:1px solid rgba(155,138,251,.28); border-radius:999px; background:rgba(155,138,251,.07);}
.kicker::before {content:""; width:6px; height:6px; border-radius:50%; background:var(--violet); box-shadow:0 0 10px var(--violet);}
.hero-title {font:800 clamp(2.2rem,1.4rem + 2.4vw,3.4rem)/1.02 var(--ui)!important; letter-spacing:-.045em!important; margin:.9rem 0 .55rem!important; padding:0!important;
  background:linear-gradient(100deg,#FFFFFF 10%,#D9D2FF 55%,#8FE9DA 100%); -webkit-background-clip:text; background-clip:text; color:transparent!important;}
.hero-sub {color:var(--muted); font-size:1rem; max-width:64ch; margin:0;}
h2, h3 {color:var(--text)!important; letter-spacing:-.02em;}
h2 {font-size:1.15rem!important; font-weight:700!important;}
h3 {font-size:1rem!important; font-weight:650!important; margin-top:1.4rem!important;}

/* Metrics */
[data-testid="stMetric"] {position:relative; overflow:hidden; background:linear-gradient(180deg, var(--surface-2), var(--surface));
  border:1px solid var(--line); border-radius:var(--radius); padding:16px 18px; min-height:96px; transition:border-color .2s, transform .2s, box-shadow .2s;}
[data-testid="stMetric"]::before {content:""; position:absolute; inset:0 0 auto 0; height:1px; background:linear-gradient(90deg, transparent, rgba(155,138,251,.7), transparent);}
[data-testid="stMetric"]:hover {border-color:var(--line-strong); transform:translateY(-2px); box-shadow:0 14px 34px -18px rgba(155,138,251,.45);}
[data-testid="stMetricLabel"] p {color:var(--muted)!important; font-size:.8rem!important; font-weight:550;}
[data-testid="stMetricValue"] {color:var(--text); font:700 clamp(1.4rem,1.6vw,1.85rem) var(--ui); letter-spacing:-.035em; font-variant-numeric:tabular-nums;}

/* Charts, tables, inputs */
[data-testid="stPlotlyChart"] {border:1px solid var(--line); border-radius:var(--radius); overflow:hidden; background:linear-gradient(180deg, var(--surface-2), var(--surface)); padding:4px;}
[data-testid="stDataFrame"] {border:1px solid var(--line); border-radius:12px; overflow:hidden;}
[data-testid="stImage"] img {border-radius:12px; border:1px solid var(--line);}
div[data-baseweb="select"] > div {background:var(--surface-2)!important; border:1px solid var(--line-strong)!important; border-radius:11px!important; min-height:44px;}
div[data-baseweb="select"] > div:hover {border-color:var(--violet)!important;}
div[data-baseweb="select"] * {color:var(--text);}
span[data-baseweb="tag"] {background:rgba(155,138,251,.18)!important; border:1px solid rgba(155,138,251,.35); border-radius:8px!important;}
[data-testid="stSegmentedControl"] button {background:var(--surface-2)!important; border-color:var(--line-strong)!important; color:var(--muted)!important; font-family:var(--mono)!important; font-size:.75rem!important;}
[data-testid="stSegmentedControl"] button[aria-pressed="true"], [data-testid="stSegmentedControl"] button[data-selected="true"], [data-testid="stSegmentedControl"] button[kind$="Active"] {
  background:linear-gradient(180deg, rgba(155,138,251,.35), rgba(155,138,251,.18))!important; border-color:var(--violet)!important; color:#fff!important;}
[data-testid="stSlider"] [role="slider"] {background:var(--violet)!important; border-color:var(--violet)!important; box-shadow:0 0 0 5px rgba(155,138,251,.18);}
[data-testid="stCaptionContainer"] {color:var(--subtle); font-size:.84rem;}
[data-testid="stAlert"] {border-radius:12px; border:1px solid var(--line-strong); background:var(--surface-2);}
hr {border-color:var(--line);}
@keyframes rise {from {opacity:0; transform:translateY(12px);} to {opacity:1; transform:none;}}
@media (prefers-reduced-motion: reduce) {*, *::before {animation:none!important; transition:none!important;}}
@media(max-width:900px) {.block-container {padding:1.2rem 1rem 3rem;}}
</style>
""", unsafe_allow_html=True)

CHART_COLORS = ["#9B8AFB", "#48D5C0", "#E9B976", "#79A9F1", "#E68D9B", "#92D1A7"]
GRID = "rgba(255,255,255,0.06)"

def style_chart(fig, height=420):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, system-ui, sans-serif", color="#A6A9C0", size=12),
        title_font=dict(family="Inter, system-ui, sans-serif", color="#EEEDF7", size=15),
        title_x=0.015,
        height=height,
        margin=dict(l=50, r=24, t=56, b=40),
        colorway=CHART_COLORS,
        xaxis=dict(gridcolor=GRID, zerolinecolor=GRID, linecolor=GRID),
        yaxis=dict(gridcolor=GRID, zerolinecolor=GRID, linecolor=GRID),
        legend=dict(title_text="", bgcolor="rgba(0,0,0,0)", font=dict(size=11)),
        hoverlabel=dict(bgcolor="#1B1E2E", bordercolor="#353A52", font=dict(color="#EEEDF7")),
    )
    return fig

def terminal_header(section, subtitle):
    st.markdown(
        f'<div class="hero"><div class="kicker">ETF ANALYTICS</div>'
        f'<h1 class="hero-title">{section}</h1><p class="hero-sub">{subtitle}</p></div>',
        unsafe_allow_html=True,
    )

# Load datasets
data = pd.read_csv(
    "data/processed/final_ml_dataset.csv"
)

results = pd.read_csv(
    "results/final_model_comparison.csv"
)

data["Date"] = pd.to_datetime(data["Date"])

# Sidebar navigation
st.sidebar.markdown(
    '<div class="brand"><div class="brand-mark"></div><div><div class="brand-name">MarketLens</div>'
    '<div class="brand-sub">ETF RESEARCH</div></div></div><div class="nav-title">NAVIGATE</div>',
    unsafe_allow_html=True,
)
pages = ["Overview", "ETF Explorer", "Diversification", "ML Research", "Risk Analysis"]
nav_labels = {
    "Overview": ":material/space_dashboard: Overview",
    "ETF Explorer": ":material/query_stats: ETF Explorer",
    "Diversification": ":material/hub: Diversification",
    "ML Research": ":material/model_training: ML Research",
    "Risk Analysis": ":material/shield: Risk Analysis",
}
page = st.sidebar.radio("Navigation", pages, format_func=lambda p: nav_labels[p], label_visibility="collapsed")
st.sidebar.markdown(
    '<div class="side-foot">COMP 4112 · DATA SCIENCE<br>RESEARCH USE ONLY<br>NOT INVESTMENT ADVICE</div>',
    unsafe_allow_html=True,
)

# Overview

# Overview
if page == "Overview":

    terminal_header("Market Overview", "ETF performance, market indicators, and downside-risk observations")

    st.markdown("### DATASET SNAPSHOT")

    col1, col2, col3 = st.columns(3)

    col1.metric("Historical Observations", f"{len(data):,}")
    col2.metric("ETFs Analyzed", data["Ticker"].nunique())
    col3.metric("ML Model Types", results["Model"].nunique())

    st.markdown("### HISTORICAL PRICE SERIES")

    selected = st.selectbox(
        "Select an ETF",
        sorted(data["Ticker"].unique()),
        index=list(sorted(data["Ticker"].unique())).index("XEQT.TO")
    )

    etf_data = data[data["Ticker"] == selected].copy()
    etf_data = etf_data.sort_values("Date")

    # Historical return
    first_price = etf_data["Close"].iloc[0]
    last_price = etf_data["Close"].iloc[-1]

    total_return = (last_price / first_price - 1) * 100

    # Annualized historical volatility
    volatility = (
        etf_data["Return_1D"].std() * (252 ** 0.5) * 100
    )

    # Maximum historical drawdown
    running_peak = etf_data["Close"].cummax()
    drawdown = (etf_data["Close"] / running_peak - 1) * 100
    max_drawdown = drawdown.min()

    col1, col2, col3 = st.columns(3)

    col1.metric("Historical Return", f"{total_return:+.2f}%")
    col2.metric("Annualized Volatility", f"{volatility:.2f}%")
    col3.metric("Maximum Drawdown", f"{max_drawdown:.2f}%")

    # Select the historical period to display
    period = st.segmented_control(
    "Chart Period",
    options=["6M", "1Y", "3Y", "5Y", "ALL"],
    default="ALL"
)
    end_date = etf_data["Date"].max()

    if period == "6M":
        start_date = end_date - pd.DateOffset(months=6)
    elif period == "1Y":
        start_date = end_date - pd.DateOffset(years=1)
    elif period == "3Y":
        start_date = end_date - pd.DateOffset(years=3)
    elif period == "5Y":
        start_date = end_date - pd.DateOffset(years=5)
    else:
        start_date = etf_data["Date"].min()

    chart_data = etf_data[
        etf_data["Date"] >= start_date
    ].copy()

    # Interactive closing-price chart
    fig = px.line(
        chart_data,
        x="Date",
        y="Close",
        title=f"{selected} — Historical Adjusted Price"
    )

    fig.update_traces(
        line_color="#9B8AFB",
        line_width=3,
        hovertemplate=(
            "Date: %{x|%b %d, %Y}"
            "<br>Price: $%{y:.2f}<extra></extra>"
        )
    )

    fig.update_layout(
       template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font_color="#A6A9C0",
    height=450,
    xaxis_title="",
    yaxis_title="Adjusted price (CAD)",
    hovermode="x unified",
    margin=dict(l=20, r=20, t=30, b=20),
    xaxis=dict(showgrid=False),
    yaxis=dict(gridcolor=GRID),
    legend=dict(
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="left",
        x=0,
        title_text=""
    )
    )
    st.plotly_chart(style_chart(fig), use_container_width=True)

    # Compare risk-event frequencies
    st.markdown("### Historical Downside Risk")

    fixed_risk = etf_data["Fixed_Risk"].mean() * 100
    adjusted_risk = etf_data["Adjusted_Risk"].mean() * 100

    col1, col2 = st.columns(2)

    col1.metric("Fixed 3% Risk Frequency", f"{fixed_risk:.2f}%")
    col2.metric(
        "Volatility-Adjusted Risk Frequency",
        f"{adjusted_risk:.2f}%"
    )

    st.caption(
        "Historical statistics are calculated from observed ETF "
        "prices. Risk frequencies describe past events, not "
        "predicted probabilities."
    )


# ETF Explorer
elif page == "ETF Explorer":

    terminal_header("ETF Explorer", "Compare historical price performance across selected ETFs")

    tickers = sorted(data["Ticker"].unique())

    selected = st.multiselect(
        "Select ETFs to compare",
        tickers,
        default=["VFV.TO", "XEQT.TO", "ZNQ.TO"]
    )

    if not selected:
        st.warning("Please select at least one ETF.")

    else:
        # Load complete historical price data
        prices = pd.read_csv(
            "data/processed/all_etfs.csv"
        )
        prices["Date"] = pd.to_datetime(prices["Date"])

        prices = prices[
            prices["Ticker"].isin(selected)
        ].copy()

        # Use only dates available for every selected ETF
        price_table = prices.pivot(
            index="Date",
            columns="Ticker",
            values="Close"
        )

        price_table = price_table.dropna()
        price_table = price_table.sort_index()

        if len(price_table) < 2:
            st.warning(
                "Not enough overlapping dates to compare "
                "these ETFs."
            )
        else:
            # Normalize every ETF on the same starting date
            growth = 100 * price_table / price_table.iloc[0]

            growth_long = (
                growth.reset_index()
                .melt(
                    id_vars="Date",
                    var_name="ETF",
                    value_name="Growth"
                )
            )

            st.markdown("### Historical Growth of $100")

            fig = px.line(
                growth_long,
                x="Date",
                y="Growth",
                color="ETF",
                color_discrete_sequence=CHART_COLORS
            )

            fig.update_traces(
    hovertemplate="$%{y:.2f}<extra>%{fullData.name}</extra>",
    line=dict(width=2.5)
)

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#A6A9C0",
                height=450,
                xaxis_title="",
                yaxis_title="Price (CAD)",
                hovermode="x unified",
                margin=dict(l=20, r=20, t=30, b=20)
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

            # Calculate comparable performance statistics
            comparison = []

            for ticker in price_table.columns:

                series = price_table[ticker]

                daily_returns = series.pct_change().dropna()

                total_return = (
                    series.iloc[-1] / series.iloc[0] - 1
                ) * 100

                volatility = (
                    daily_returns.std() * (252 ** 0.5) * 100
                )

                running_peak = series.cummax()
                drawdown = (
                    series / running_peak - 1
                ) * 100

                comparison.append({
                    "ETF": ticker,
                    "Total Return (%)": round(
                        total_return, 2
                    ),
                    "Annualized Volatility (%)": round(
                        volatility, 2
                    ),
                    "Maximum Drawdown (%)": round(
                        drawdown.min(), 2
                    )
                })

            comparison_df = pd.DataFrame(comparison)

            st.markdown("### Performance Comparison")

            st.dataframe(
                comparison_df,
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                f"Common comparison period: "
                f"{price_table.index.min():%Y-%m-%d} to "
                f"{price_table.index.max():%Y-%m-%d}. "
                "Returns are based on the collected "
                "adjusted-price series and exclude "
                "personal trading costs and taxes."
            )


# Diversification
elif page == "Diversification":

    terminal_header("Diversification", "Correlation structure of historical ETF daily returns")

    returns = data.pivot(
        index="Date",
        columns="Ticker",
        values="Return_1D"
    )

    correlation = returns.corr()

    fig = px.imshow(
        correlation,
        text_auto=".2f",
        color_continuous_scale=[[0, "#48D5C0"], [0.5, "#151826"], [1, "#9B8AFB"]],
        zmin=-1,
        zmax=1,
        title="ETF Daily Return Correlation"
    )

    fig.update_layout(template="plotly_dark")

    st.plotly_chart(style_chart(fig), use_container_width=True)


# ML Research
elif page == "ML Research":

    terminal_header("ML Research", "Downside-risk classification · 2025 validation period")

    target = st.selectbox(
        "Risk definition",
        ["Fixed_Risk", "Adjusted_Risk"]
    )

    model_name = st.selectbox(
    "Classification model",
    [
        "Logistic Regression",
        "Random Forest",
        "Neural Network"
    ]
)

    model_id = (
        target + "_" + model_name.replace(" ", "_")
    )

    file_path = (
        f"results/ml_research/{model_id}_predictions.csv"
    )

    predictions = pd.read_csv(file_path)

    from sklearn.metrics import (
        precision_score,
        recall_score,
        f1_score,
        confusion_matrix
    )

    threshold = st.slider(
        "Classification threshold",
        min_value=0.05,
        max_value=0.95,
        value=0.50,
        step=0.05
    )

    st.caption(
    "Higher thresholds require stronger model confidence "
    "before classifying an ETF observation as high risk. "
    "If no observations exceed the selected threshold, "
    "precision, recall, and F1 are reported as zero."
)

    actual = predictions["Actual"]
    predicted = (
        predictions["Probability"] >= threshold
    ).astype(int)

    precision = precision_score(
        actual, predicted, zero_division=0
    )

    recall = recall_score(
        actual, predicted, zero_division=0
    )

    f1 = f1_score(
        actual, predicted, zero_division=0
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Precision", f"{precision:.3f}")
    col2.metric("Recall", f"{recall:.3f}")
    col3.metric("F1 Score", f"{f1:.3f}")

    st.subheader("Confusion Matrix")

    cm = confusion_matrix(
        actual, predicted, labels=[0, 1]
    )

    fig = px.imshow(
        cm,
        text_auto=True,
        x=["Predicted Low", "Predicted High"],
        y=["Actual Low", "Actual High"],
        color_continuous_scale=[[0, "#151826"], [1, "#9B8AFB"]],
        title="Classification Results"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#A6A9C0",
        height=400
    )

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )

    st.subheader("Precision–Recall Curve")

    curve = pd.read_csv(
        f"results/ml_research/{model_id}_curve.csv"
    )

    fig_pr = px.line(
        curve,
        x="Recall",
        y="Precision",
        title="Precision vs Recall"
    )

    fig_pr.update_traces(
        line_color="#9B8AFB",
        line_width=3
    )

    fig_pr.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#A6A9C0",
        height=400,
        xaxis_range=[0, 1],
        yaxis_range=[0, 1]
    )

    st.plotly_chart(
        style_chart(fig_pr, height=400),
        use_container_width=True
    )

    st.caption(
        "These are 2025 validation results. "
        "The classification threshold is adjustable "
        "for exploratory analysis. "
        "The 2026 period is not represented as an "
        "independent untouched test set."
    )


# Risk Analysis
elif page == "Risk Analysis":

    terminal_header("Risk Analysis", "Observed five-day downside event frequencies by ETF")

    risk_summary = data.groupby("Ticker")[
        ["Fixed_Risk", "Adjusted_Risk"]
    ].mean() * 100

    risk_summary = risk_summary.reset_index()

    fig = px.bar(
        risk_summary,
        x="Ticker",
        y=["Fixed_Risk", "Adjusted_Risk"],
        barmode="group",
        color_discrete_sequence=CHART_COLORS,
        title="Risk Event Frequency by ETF"
    )

    fig.update_layout(template="plotly_dark")

    st.plotly_chart(style_chart(fig), use_container_width=True)

    st.write(
        "Fixed risk identifies a decline of at least "
        "3% over five trading days. Adjusted risk "
        "uses each ETF's recent volatility."
    )
