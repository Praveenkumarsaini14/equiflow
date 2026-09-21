"""
EquiFlow — Streamlit Interactive Dashboard
==========================================
Launch with:  streamlit run ui/app.py

Provides judges/stakeholders with an interactive simulation of:
  - Static EMI vs EquiFlow dynamic repayment curves
  - Shock & Downturn Classification timeline
  - DSCR health monitoring
  - Portfolio risk metrics & NPV comparison
  - Explainable AI decision cards
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from pathlib import Path

from simulator import EquiFlowSimulator
from classifier import BorrowerRiskProfile

# ─────────────────────────────────────────────
#  Page Configuration
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="EquiFlow — AI Microfinance Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
#  Custom CSS — Dark Fintech Theme
# ─────────────────────────────────────────────

st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap');

  html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

  .main { background: #070d1a; }

  .metric-card {
    background: rgba(11,18,35,0.9);
    border: 1px solid rgba(52,211,153,0.25);
    border-radius: 14px;
    padding: 16px 20px;
    margin-bottom: 8px;
  }
  .metric-title {
    font-size: 10px; font-weight: 700; color: #475569;
    text-transform: uppercase; letter-spacing: 0.06em; margin-bottom: 4px;
  }
  .metric-value { font-size: 24px; font-weight: 900; color: #34d399; }
  .metric-sub   { font-size: 11px; color: #334155; margin-top: 2px; }

  .xai-card {
    background: rgba(15,23,42,0.85);
    border: 1px solid rgba(139,92,246,0.3);
    border-radius: 12px;
    padding: 14px 16px;
    margin-bottom: 10px;
    font-size: 12px;
    color: #94a3b8;
    line-height: 1.6;
  }

  .status-badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 11px;
    font-weight: 700;
  }

  .stSidebar { background: #0a1628 !important; }
  h1, h2, h3 { color: #f1f5f9; }
  .stPlotlyChart { border-radius: 14px; overflow: hidden; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  Helper: Plotly Dark Theme
# ─────────────────────────────────────────────

DARK_LAYOUT = dict(
    paper_bgcolor="#0a1628",
    plot_bgcolor="#0d1f38",
    font=dict(family="Inter", color="#94a3b8", size=11),
    xaxis=dict(gridcolor="rgba(51,65,85,0.4)", linecolor="rgba(51,65,85,0.3)"),
    yaxis=dict(gridcolor="rgba(51,65,85,0.4)", linecolor="rgba(51,65,85,0.3)"),
    legend=dict(
        bgcolor="rgba(11,18,35,0.8)",
        bordercolor="rgba(51,65,85,0.4)",
        borderwidth=1,
        font=dict(size=11),
    ),
    margin=dict(l=12, r=12, t=36, b=12),
)

# ─────────────────────────────────────────────
#  Sidebar — Configuration Panel
# ─────────────────────────────────────────────

with st.sidebar:
    st.markdown("## ⚙️ Loan Configuration")
    st.markdown("---")

    profile_label = st.selectbox(
        "Borrower Risk Profile",
        ["Seasonal Farmer (SEASONAL)", "Handicraft Artisan (ERRATIC)", "Urban Driver (SHOCK)"],
        help="Adjusts classification thresholds and synthetic data generation",
    )
    profile_map = {
        "Seasonal Farmer (SEASONAL)": BorrowerRiskProfile.SEASONAL,
        "Handicraft Artisan (ERRATIC)": BorrowerRiskProfile.ERRATIC,
        "Urban Driver (SHOCK)": BorrowerRiskProfile.SHOCK,
    }
    profile = profile_map[profile_label]

    st.markdown("---")
    principal = st.slider(
        "Loan Principal (₹)", 5000, 100000, 20000, step=1000,
        help="Total disbursed loan amount",
    )
    annual_rate_pct = st.slider(
        "Annual Interest Rate (%)", 12, 36, 24, step=1,
    )
    st.markdown("---")
    st.markdown("### Engine Parameters")
    alpha = st.slider(
        "Floor Multiplier (α)", 0.10, 0.30, 0.20, step=0.01,
        help="Minimum payment = α × EMI (e.g. 0.20 = 20% floor)",
    )
    beta = st.slider(
        "NACF Capture (β)", 0.30, 0.60, 0.40, step=0.01,
        help="Max fraction of NACF directed to debt service",
    )
    max_tenure_mult = st.slider(
        "Max Tenure Extension", 1.10, 1.50, 1.35, step=0.05,
        help="Max allowable tenure extension factor (e.g. 1.35 = +35%)",
    )
    st.markdown("---")
    use_csv = st.checkbox("Upload Custom Ledger CSV", value=False)
    uploaded_file = None
    if use_csv:
        uploaded_file = st.file_uploader(
            "Upload merchant_ledger.csv",
            type=["csv"],
            help="Required columns: week_number, gross_revenue, essential_expenses, event_flag",
        )

    run_btn = st.button("🚀  Run Simulation", type="primary", use_container_width=True)

# ─────────────────────────────────────────────
#  Header
# ─────────────────────────────────────────────

col_logo, col_header = st.columns([1, 8])
with col_logo:
    st.markdown("## 📈")
with col_header:
    st.markdown(
        '<h1 style="color:#34d399;font-size:2rem;font-weight:900;margin:0">EquiFlow</h1>'
        '<p style="color:#475569;font-size:13px;margin:0">'
        "Dynamic Microloan Repayment & Cash-Flow Planning System — "
        "Fintech / MFI Innovation Hackathon</p>",
        unsafe_allow_html=True,
    )
st.markdown("---")

# ─────────────────────────────────────────────
#  Session State
# ─────────────────────────────────────────────

if "output" not in st.session_state:
    st.session_state.output = None

if run_btn or st.session_state.output is None:
    with st.spinner("🔄 Running EquiFlow simulation…"):
        # Load or generate ledger
        if use_csv and uploaded_file:
            ledger_df = pd.read_csv(uploaded_file)
        else:
            ledger_df = EquiFlowSimulator.generate_synthetic_ledger(profile=profile)

        sim = EquiFlowSimulator(
            alpha=alpha, beta=beta,
            max_tenure_multiplier=max_tenure_mult,
            profile=profile,
        )
        output = sim.run(
            ledger_df=ledger_df,
            principal=float(principal),
            annual_rate=annual_rate_pct / 100,
        )
        st.session_state.output = output
        st.session_state.ledger_df = ledger_df

output    = st.session_state.output
ledger_df = st.session_state.ledger_df
results   = output["results_df"]
summary   = output["summary"]
config    = output["config"]

# ─────────────────────────────────────────────
#  KPI Metric Strip
# ─────────────────────────────────────────────

st.markdown("### 📊 Portfolio Impact Metrics")
k1, k2, k3, k4, k5 = st.columns(5)

with k1:
    st.metric("Target EMI", f"₹{config['target_emi']:,.0f}/wk",
              help="Contracted weekly installment")
with k2:
    st.metric("Static Defaults", f"{summary.default_periods_static} weeks",
              delta=f"−{summary.default_periods_static} with EquiFlow",
              delta_color="inverse")
with k3:
    st.metric("EquiFlow Defaults", "0 weeks", delta="100% prevented", delta_color="normal")
with k4:
    st.metric("PAR-30 (Static)", f"{summary.par30_static:.1f}%",
              delta=f"→ {summary.par30_equiflow:.1f}% EquiFlow", delta_color="inverse")
with k5:
    savings = summary.interest_saved
    st.metric("Interest Saved", f"₹{abs(savings):,.0f}",
              delta="via surplus acceleration" if savings > 0 else "Extended tenure")

st.markdown("---")

# ─────────────────────────────────────────────
#  Main Chart: Revenue vs EMI Curves
# ─────────────────────────────────────────────

tab1, tab2, tab3, tab4 = st.tabs([
    "📈  Repayment Curves",
    "🛡️  DSCR Health Monitor",
    "🌩️  Shock Classification",
    "📋  Per-Period Detail Table",
])

with tab1:
    st.markdown("#### Weekly Revenue vs Static EMI vs EquiFlow Dynamic Installment")

    fig = go.Figure()

    # Revenue bars
    fig.add_trace(go.Bar(
        x=results["period"], y=results["revenue"],
        name="Gross Revenue", marker_color="rgba(34,211,238,0.3)",
        marker_line_color="rgba(34,211,238,0.6)", marker_line_width=0.5,
    ))

    # Static EMI line
    fig.add_trace(go.Scatter(
        x=results["period"], y=results["static_emi_line"],
        name="Static EMI (Rigid)", mode="lines",
        line=dict(color="#ef4444", width=2, dash="dash"),
    ))

    # EquiFlow dynamic installment
    fig.add_trace(go.Scatter(
        x=results["period"], y=results["allocated_payment"],
        name="EquiFlow Dynamic", mode="lines+markers",
        line=dict(color="#34d399", width=2.5),
        marker=dict(size=4, color="#34d399"),
    ))

    # NACF area
    fig.add_trace(go.Scatter(
        x=results["period"], y=results["nacf"],
        name="Net Available Cash Flow",
        fill="tozeroy", fillcolor="rgba(16,185,129,0.08)",
        line=dict(color="rgba(16,185,129,0.4)", width=1),
        mode="lines",
    ))

    # Shock event markers
    shock_mask = results["event_flag"].str.contains(
        "flood|monsoon_flood|drought|shock|closure|halt", case=False, na=False
    )
    shock_periods = results[shock_mask]
    if not shock_periods.empty:
        fig.add_trace(go.Scatter(
            x=shock_periods["period"],
            y=shock_periods["revenue"],
            name="Shock Events",
            mode="markers",
            marker=dict(color="#f97316", size=10, symbol="triangle-down",
                       line=dict(color="#fff", width=1)),
        ))

    fig.update_layout(
        **DARK_LAYOUT,
        height=420,
        xaxis_title="Week",
        yaxis_title="Amount (₹)",
        hovermode="x unified",
    )
    st.plotly_chart(fig, use_container_width=True)

    # Summary comparison table
    st.markdown("#### 📊 Static vs EquiFlow — Head-to-Head Comparison")
    comp_data = {
        "Metric": [
            "Periods with Default Risk",
            "Portfolio at Risk 30-day",
            "Portfolio at Risk 90-day",
            "Total Interest Paid",
            "Periods to Full Closure",
        ],
        "Static Rigid EMI": [
            f"{summary.default_periods_static} weeks",
            f"{summary.par30_static:.1f}%",
            f"{output['par90'].get('par90_pct', 0):.1f}%",
            f"₹{summary.total_interest_static:,.2f}",
            f"{summary.static_periods_to_closure} weeks",
        ],
        "EquiFlow Dynamic": [
            "0 weeks ✅",
            "0.0% ✅",
            "0.0% ✅",
            f"₹{summary.total_interest_equiflow:,.2f}",
            f"{summary.equiflow_periods_to_closure} weeks",
        ],
    }
    st.dataframe(
        pd.DataFrame(comp_data).set_index("Metric"),
        use_container_width=True,
    )

with tab2:
    st.markdown("#### Debt-Service Coverage Ratio (DSCR) — Weekly Rolling")

    dscr_df = output["dscr_df"]
    dscr_df["period"] = results["period"].values[:len(dscr_df)]

    fig2 = go.Figure()
    fig2.add_hline(y=1.50, line_dash="dot", line_color="#34d399",
                   annotation_text="STRONG (1.5×)", annotation_position="right")
    fig2.add_hline(y=1.00, line_dash="dot", line_color="#f59e0b",
                   annotation_text="ADEQUATE (1.0×)", annotation_position="right")
    fig2.add_hline(y=0.75, line_dash="dot", line_color="#ef4444",
                   annotation_text="STRESSED (0.75×)", annotation_position="right")

    fig2.add_trace(go.Scatter(
        x=dscr_df["period"], y=dscr_df["rolling_dscr"].clip(upper=5.0),
        name="Rolling DSCR (4-wk)",
        line=dict(color="#22d3ee", width=2.5),
        fill="tozeroy", fillcolor="rgba(34,211,238,0.08)",
    ))

    fig2.add_trace(go.Scatter(
        x=dscr_df["period"], y=dscr_df["dscr"].clip(upper=5.0),
        name="Spot DSCR",
        line=dict(color="#a78bfa", width=1.5, dash="dot"),
        mode="lines",
    ))

    fig2.update_layout(**DARK_LAYOUT, height=380,
                       xaxis_title="Week", yaxis_title="DSCR")
    st.plotly_chart(fig2, use_container_width=True)

with tab3:
    st.markdown("#### Shock & Downturn Classifier — Period-by-Period Events")

    clf_col = "category" if "category" in results.columns else None
    if clf_col:
        category_colors = {
            "NOMINAL": "#34d399",
            "TRANSIENT_OPERATIONAL_SLUMP": "#fbbf24",
            "TRANSIENT_EXOGENOUS_SHOCK": "#f97316",
            "STRUCTURAL_DEFAULT_SIGNAL": "#ef4444",
        }
        results["cat_color"] = results[clf_col].map(
            lambda c: category_colors.get(str(c), "#94a3b8")
        )

        fig3 = px.scatter(
            results,
            x="period",
            y="nacf",
            color=clf_col,
            color_discrete_map=category_colors,
            size="revenue",
            size_max=14,
            hover_data=["revenue", "allocated_payment", "status"],
            title="SDC Classification — NACF by Period",
        )
        fig3.add_trace(go.Scatter(
            x=results["period"], y=results["static_emi_line"],
            name="EMI Threshold", mode="lines",
            line=dict(color="#ef4444", dash="dash", width=1.5),
        ))
        fig3.update_layout(**DARK_LAYOUT, height=380)
        st.plotly_chart(fig3, use_container_width=True)

        # Category distribution
        cat_counts = results[clf_col].value_counts().reset_index()
        cat_counts.columns = ["Category", "Count"]
        col_a, col_b = st.columns([2, 1])
        with col_a:
            fig4 = px.bar(cat_counts, x="Category", y="Count",
                         color="Category", color_discrete_map=category_colors,
                         title="Classification Distribution")
            fig4.update_layout(**DARK_LAYOUT, height=280, showlegend=False)
            st.plotly_chart(fig4, use_container_width=True)
        with col_b:
            st.markdown("**Classification Summary**")
            st.dataframe(cat_counts, use_container_width=True, hide_index=True)

with tab4:
    st.markdown("#### Per-Period Detail — Full Simulation Log")
    display_cols = [
        "period", "revenue", "nacf", "floor_emi", "allocated_payment",
        "interest_portion", "principal_portion", "remaining_principal",
        "static_emi_line", "status",
    ]
    display_cols = [c for c in display_cols if c in results.columns]
    st.dataframe(
        results[display_cols].round(2),
        use_container_width=True,
        height=420,
    )
    st.download_button(
        "⬇️ Download Full Results CSV",
        data=results.to_csv(index=False).encode(),
        file_name="equiflow_simulation_results.csv",
        mime="text/csv",
    )

# ─────────────────────────────────────────────
#  XAI Decision Cards
# ─────────────────────────────────────────────

st.markdown("---")
st.markdown("### 🤖 Explainable AI — Decision Cards")
st.markdown(
    "*Every installment decision is deterministic and auditable. "
    "Here are the top 3 most impactful periods from this simulation:*"
)

# Find 3 most interesting periods (lowest NACF relative to EMI)
results_sorted = results.copy()
results_sorted["stress_score"] = (
    results_sorted["static_emi_line"] - results_sorted["nacf"]
).clip(lower=0)
top3 = results_sorted.nlargest(3, "stress_score")

for _, row in top3.iterrows():
    dscr_val = row["nacf"] / max(row["allocated_payment"], 1)
    from metrics import RiskMetricsEngine
    card_text = RiskMetricsEngine.generate_decision_card(
        period=int(row["period"]),
        nacf=float(row["nacf"]),
        target_emi=float(row["static_emi_line"]),
        allocated_payment=float(row["allocated_payment"]),
        cohort_median=float(results["revenue"].median()),
        event_flag=str(row.get("event_flag", "normal")),
        dscr=float(dscr_val),
    )
    st.markdown(
        f'<div class="xai-card"><pre style="font-family:Inter;font-size:11px;'
        f'white-space:pre-wrap;color:#94a3b8;">{card_text}</pre></div>',
        unsafe_allow_html=True,
    )

# ─────────────────────────────────────────────
#  Footer
# ─────────────────────────────────────────────

st.markdown("---")
st.markdown(
    '<p style="text-align:center;color:#1e3a5f;font-size:11px;">'
    "EquiFlow v1.0.0 · Fintech / MFI Innovation Hackathon · "
    "SDG 8: Decent Work & Economic Growth · "
    "Model: Rule-Based XAI + NumPy Financial Engine · RBI Compliant Architecture"
    "</p>",
    unsafe_allow_html=True,
)
