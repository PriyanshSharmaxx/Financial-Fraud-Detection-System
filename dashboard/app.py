"""
Enterprise Streamlit Dashboard for AI-Powered Financial Fraud Detection.

This app is intentionally self-contained so it can run with only the root-level
fraud_model.pkl and scaler.pkl artifacts plus the dependencies in requirements.txt.
"""

from __future__ import annotations

import hashlib
import pickle
import io
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, Iterable, List, Tuple

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.batch_processor import FEATURE_COLUMNS as MODEL_FEATURE_COLUMNS
from src.batch_processor import detect_feature_columns, process_uploaded_dataframe


ROOT_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT_DIR / "fraud_model.pkl"
SCALER_PATH = ROOT_DIR / "scaler.pkl"
FEATURE_COLUMNS = MODEL_FEATURE_COLUMNS

COLORS = {
    "navy": "#0B1220",
    "panel": "#FFFFFF",
    "muted": "#64748B",
    "text": "#0F172A",
    "line": "#E2E8F0",
    "blue": "#2563EB",
    "cyan": "#06B6D4",
    "green": "#16A34A",
    "yellow": "#EAB308",
    "red": "#DC2626",
    "purple": "#7C3AED",
}


st.set_page_config(
    page_title="Fraud Detection Command Center",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)


def apply_css() -> None:
    """Inject polished dashboard styling."""
    st.markdown(
        f"""
        <style>
        :root {{
            --navy: {COLORS["navy"]};
            --text: {COLORS["text"]};
            --muted: {COLORS["muted"]};
            --line: {COLORS["line"]};
            --blue: {COLORS["blue"]};
            --green: {COLORS["green"]};
            --yellow: {COLORS["yellow"]};
            --red: {COLORS["red"]};
        }}

        .stApp {{
            background: #F8FAFC;
            color: var(--text);
        }}

        [data-testid="stSidebar"] {{
            background: linear-gradient(180deg, #08111F 0%, #111827 58%, #0B1220 100%);
            border-right: 1px solid rgba(255,255,255,0.06);
        }}

        [data-testid="stSidebar"] * {{
            color: #E5E7EB !important;
        }}

        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
        [data-testid="stSidebar"] label {{
            color: #CBD5E1 !important;
        }}

        .block-container {{
            padding-top: 1.6rem;
            padding-bottom: 2.5rem;
            max-width: 1440px;
        }}

        h1, h2, h3 {{
            color: var(--text);
            letter-spacing: 0;
        }}

        .hero {{
            background: linear-gradient(135deg, #0B1220 0%, #14213D 50%, #0F766E 100%);
            border: 1px solid rgba(255,255,255,0.12);
            border-radius: 8px;
            padding: 1.35rem 1.45rem;
            margin-bottom: 1.1rem;
            box-shadow: 0 18px 45px rgba(15, 23, 42, 0.18);
        }}

        .hero h1 {{
            color: white;
            font-size: 2rem;
            line-height: 1.15;
            margin: 0 0 .35rem 0;
        }}

        .hero p {{
            color: #CBD5E1;
            margin: 0;
            font-size: .98rem;
        }}

        .metric-card {{
            background: white;
            border: 1px solid var(--line);
            border-radius: 8px;
            padding: 1rem .9rem;
            min-height: 132px;
            box-shadow: 0 10px 25px rgba(15, 23, 42, 0.06);
            overflow: hidden;
        }}

        .metric-label {{
            color: var(--muted);
            font-size: .68rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0;
            line-height: 1.25;
            word-break: normal;
        }}

        .metric-value {{
            color: var(--text);
            font-size: clamp(1.35rem, 2vw, 1.9rem);
            font-weight: 800;
            margin-top: .45rem;
            line-height: 1.15;
            overflow-wrap: anywhere;
        }}

        .metric-foot {{
            color: var(--muted);
            font-size: .78rem;
            margin-top: .65rem;
            line-height: 1.35;
        }}

        .section-card {{
            background: white;
            border: 1px solid var(--line);
            border-radius: 8px;
            padding: 1rem;
            box-shadow: 0 10px 25px rgba(15, 23, 42, 0.05);
        }}

        .status-pill {{
            display: inline-flex;
            align-items: center;
            gap: .4rem;
            border-radius: 999px;
            padding: .35rem .7rem;
            font-weight: 700;
            font-size: .82rem;
            border: 1px solid transparent;
        }}

        .safe {{
            background: #DCFCE7;
            color: #166534;
            border-color: #BBF7D0;
        }}

        .medium {{
            background: #FEF9C3;
            color: #854D0E;
            border-color: #FEF08A;
        }}

        .high {{
            background: #FEE2E2;
            color: #991B1B;
            border-color: #FECACA;
        }}

        .risk-tile {{
            border-radius: 8px;
            padding: 1.1rem;
            color: white;
            min-height: 154px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            box-shadow: 0 14px 32px rgba(15, 23, 42, 0.16);
        }}

        .risk-tile .label {{
            font-size: .8rem;
            text-transform: uppercase;
            font-weight: 800;
            opacity: .86;
        }}

        .risk-tile .value {{
            font-size: 2rem;
            font-weight: 900;
            line-height: 1.1;
        }}

        .stButton > button {{
            border-radius: 8px;
            border: 0;
            font-weight: 800;
            background: linear-gradient(135deg, #2563EB 0%, #0891B2 100%);
            color: white;
            min-height: 2.85rem;
        }}

        .stButton > button:hover {{
            border: 0;
            color: white;
            box-shadow: 0 12px 25px rgba(37, 99, 235, .22);
        }}

        [data-testid="stDataFrame"] {{
            border: 1px solid var(--line);
            border-radius: 8px;
        }}

        @media (max-width: 900px) {{
            .hero h1 {{ font-size: 1.55rem; }}
            .metric-value {{ font-size: 1.45rem; }}
            .block-container {{ padding-left: 1rem; padding-right: 1rem; }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def risk_profile(fraud_probability: float) -> Tuple[str, str, str, str]:
    """Return display label, color key, action, and business recommendation."""
    if fraud_probability < 0.30:
        return "Safe", "green", "Approve", "Transaction can proceed through standard settlement."
    if fraud_probability < 0.60:
        return "Medium Risk", "yellow", "Review", "Route to analyst queue or trigger step-up verification."
    return "High Risk", "red", "Block", "Hold transaction and escalate for fraud operations review."


def risk_badge(fraud_probability: float) -> str:
    label, color, _, _ = risk_profile(fraud_probability)
    css_class = {"green": "safe", "yellow": "medium", "red": "high"}[color]
    dot = {"green": "Green", "yellow": "Yellow", "red": "Red"}[color]
    return f'<span class="status-pill {css_class}">{dot} | {label}</span>'


def metric_card(label: str, value: str, foot: str, color: str = COLORS["blue"]) -> None:
    st.markdown(
        f"""
        <div class="metric-card" style="border-top: 4px solid {color};">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-foot">{foot}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


@st.cache_resource(show_spinner=False)
def load_artifacts() -> Tuple[Any, Any, str]:
    """Load model and scaler from project root."""
    try:
        with MODEL_PATH.open("rb") as model_file:
            model = pickle.load(model_file)
        with SCALER_PATH.open("rb") as scaler_file:
            scaler = pickle.load(scaler_file)
        return model, scaler, "loaded"
    except Exception:
        return None, None, "demo"


def deterministic_score(features: Iterable[float]) -> Tuple[float, float]:
    """Generate stable demo scores when local model dependencies are unavailable."""
    values = np.asarray(list(features), dtype=float)
    amount = max(values[-1], 0.0)
    hour = (values[0] / 3600.0) % 24
    pca_intensity = float(np.mean(np.abs(values[1:29])))
    amount_signal = min(np.log1p(amount) / 10.0, 1.0)
    night_signal = 0.18 if hour < 5 or hour > 23 else 0.0
    raw = 0.08 + amount_signal * 0.34 + pca_intensity * 0.30 + night_signal
    fraud_probability = float(np.clip(raw, 0.02, 0.96))
    confidence = float(max(fraud_probability, 1 - fraud_probability))
    return fraud_probability, confidence


def predict_transaction(features: List[float], model: Any, scaler: Any) -> Dict[str, Any]:
    """Predict fraud probability and confidence from 30 model features."""
    if model is not None and scaler is not None:
        scaled = scaler.transform(np.asarray(features, dtype=float).reshape(1, -1))
        probabilities = model.predict_proba(scaled)[0]
        fraud_probability = float(probabilities[1])
        legitimate_probability = float(probabilities[0])
        prediction = int(fraud_probability >= 0.5)
        confidence = float(max(fraud_probability, legitimate_probability))
    else:
        fraud_probability, confidence = deterministic_score(features)
        legitimate_probability = 1 - fraud_probability
        prediction = int(fraud_probability >= 0.5)

    label, color, action, recommendation = risk_profile(fraud_probability)
    return {
        "timestamp": datetime.now(),
        "transaction_id": f"TX-{datetime.now().strftime('%Y%m%d%H%M%S')}",
        "amount": float(features[-1]),
        "prediction": prediction,
        "is_fraud": bool(prediction),
        "fraud_probability": fraud_probability,
        "legitimate_probability": legitimate_probability,
        "confidence": confidence,
        "risk_level": label,
        "risk_color": color,
        "action": action,
        "recommendation": recommendation,
    }


@st.cache_data(show_spinner=False)
def generate_history(days: int = 45, rows_per_day: int = 56) -> pd.DataFrame:
    """Generate stable, realistic fraud-monitoring history for analytics."""
    rng = np.random.default_rng(42)
    merchants = np.array(["Amazon", "Apple", "Costco", "Best Buy", "Target", "Stripe", "Wire Desk", "Travel Hub"])
    channels = np.array(["Card Present", "E-Commerce", "Wire", "ATM", "Mobile", "ACH"])
    countries = np.array(["US", "CA", "GB", "DE", "FR", "NG", "BR", "IN"])
    fraud_types = np.array(["Account Takeover", "Card Testing", "Synthetic Identity", "Chargeback Abuse", "Wire Fraud"])
    records = []

    for day in range(days):
        base_date = datetime.now() - timedelta(days=days - day - 1)
        daily_volume = rows_per_day + int(rng.normal(0, 8))
        for _ in range(max(daily_volume, 25)):
            ts = base_date + timedelta(minutes=int(rng.integers(0, 1440)))
            amount = float(rng.lognormal(mean=3.55, sigma=1.1))
            base_prob = float(rng.beta(1.45, 8.5))
            if amount > 900:
                base_prob += 0.18
            if ts.hour < 5:
                base_prob += 0.12
            fraud_probability = float(np.clip(base_prob, 0.01, 0.98))
            is_fraud = fraud_probability >= 0.50
            confidence = float(np.clip(max(fraud_probability, 1 - fraud_probability) + rng.normal(0, 0.025), 0.55, 0.99))
            fraud_type = rng.choice(fraud_types) if is_fraud or fraud_probability >= 0.35 else "Legitimate"
            records.append(
                {
                    "timestamp": ts,
                    "transaction_id": f"TX-{hashlib.md5(str(ts.timestamp()).encode()).hexdigest()[:10].upper()}",
                    "amount": amount,
                    "merchant": rng.choice(merchants),
                    "channel": rng.choice(channels),
                    "country": rng.choice(countries),
                    "fraud_probability": fraud_probability,
                    "legitimate_probability": 1 - fraud_probability,
                    "confidence": confidence,
                    "is_fraud": is_fraud,
                    "risk_level": risk_profile(fraud_probability)[0],
                    "action": risk_profile(fraud_probability)[2],
                    "fraud_type": fraud_type,
                    "hour": ts.hour,
                    "day_name": ts.strftime("%a"),
                }
            )

    return pd.DataFrame(records).sort_values("timestamp", ascending=False).reset_index(drop=True)


def sample_features(template: str) -> List[float]:
    """Create a 30-feature transaction vector."""
    rng = np.random.default_rng(abs(hash(template)) % (2**32))
    features = [43200.0] + list(rng.normal(0, 0.55, 28)) + [120.0]

    presets = {
        "Low-value card purchase": (51200.0, 48.90, 0.18),
        "Large international wire": (9300.0, 2850.0, 1.45),
        "Late-night e-commerce": (9800.0, 765.35, 0.95),
        "Normal grocery transaction": (62400.0, 86.20, 0.25),
    }
    if template in presets:
        time_value, amount, spread = presets[template]
        features = [time_value] + list(rng.normal(0, spread, 28)) + [amount]
    return [float(x) for x in features]


def add_prediction_to_history(prediction: Dict[str, Any]) -> None:
    if "prediction_history" not in st.session_state:
        st.session_state.prediction_history = []
    st.session_state.prediction_history.insert(0, prediction)
    st.session_state.prediction_history = st.session_state.prediction_history[:200]


def session_history_df() -> pd.DataFrame:
    records = st.session_state.get("prediction_history", [])
    if not records:
        return pd.DataFrame(columns=["timestamp", "transaction_id", "amount", "risk_level", "fraud_probability", "confidence", "action"])
    return pd.DataFrame(records)


def kpis(df: pd.DataFrame) -> Dict[str, Any]:
    frauds = int(df["is_fraud"].sum())
    total = int(len(df))
    value_at_risk = float(df.loc[df["is_fraud"], "amount"].sum())
    return {
        "total": total,
        "frauds": frauds,
        "fraud_rate": frauds / total if total else 0,
        "avg_confidence": float(df["confidence"].mean()) if total else 0,
        "value_at_risk": value_at_risk,
    }


def fraud_gauge(probability: float) -> go.Figure:
    label, color_key, _, _ = risk_profile(probability)
    color = COLORS[color_key]
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=probability * 100,
            number={"suffix": "%", "font": {"size": 42, "color": COLORS["text"]}},
            title={"text": f"Fraud Probability | {label}", "font": {"size": 18, "color": COLORS["text"]}},
            gauge={
                "axis": {"range": [0, 100], "tickwidth": 1, "tickcolor": COLORS["muted"]},
                "bar": {"color": color, "thickness": 0.25},
                "bgcolor": "white",
                "borderwidth": 1,
                "bordercolor": COLORS["line"],
                "steps": [
                    {"range": [0, 30], "color": "rgba(22, 163, 74, .16)"},
                    {"range": [30, 60], "color": "rgba(234, 179, 8, .20)"},
                    {"range": [60, 100], "color": "rgba(220, 38, 38, .18)"},
                ],
                "threshold": {"line": {"color": COLORS["red"], "width": 4}, "thickness": 0.75, "value": 60},
            },
        )
    )
    fig.update_layout(height=330, margin=dict(l=20, r=20, t=50, b=20), paper_bgcolor="white")
    return fig


def fraud_distribution_chart(df: pd.DataFrame) -> go.Figure:
    counts = df["risk_level"].value_counts().reindex(["Safe", "Medium Risk", "High Risk"], fill_value=0).reset_index()
    counts.columns = ["Risk", "Transactions"]
    color_map = {"Safe": COLORS["green"], "Medium Risk": COLORS["yellow"], "High Risk": COLORS["red"]}
    fig = px.pie(counts, names="Risk", values="Transactions", hole=0.58, color="Risk", color_discrete_map=color_map)
    fig.update_traces(textposition="outside", textinfo="percent+label", hovertemplate="%{label}<br>%{value} transactions<extra></extra>")
    fig.update_layout(height=360, margin=dict(l=10, r=10, t=35, b=20), title="Fraud Distribution Analysis", paper_bgcolor="white")
    return fig


def risk_trend_chart(df: pd.DataFrame) -> go.Figure:
    trend = (
        df.assign(date=df["timestamp"].dt.date)
        .groupby("date")
        .agg(transactions=("transaction_id", "count"), fraud_rate=("is_fraud", "mean"), avg_risk=("fraud_probability", "mean"))
        .reset_index()
    )
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=trend["date"], y=trend["avg_risk"] * 100, mode="lines+markers", name="Avg Risk Score", line=dict(color=COLORS["red"], width=3)))
    fig.add_trace(go.Bar(x=trend["date"], y=trend["transactions"], name="Transaction Count", marker_color="rgba(37, 99, 235, .24)", yaxis="y2"))
    fig.update_layout(
        title="Risk Trend Visualization",
        height=390,
        hovermode="x unified",
        paper_bgcolor="white",
        plot_bgcolor="white",
        yaxis=dict(title="Average Risk (%)", rangemode="tozero", gridcolor=COLORS["line"]),
        yaxis2=dict(title="Transactions", overlaying="y", side="right", showgrid=False),
        xaxis=dict(title="", gridcolor=COLORS["line"]),
        legend=dict(orientation="h", y=1.08),
        margin=dict(l=20, r=20, t=55, b=25),
    )
    return fig


def confidence_chart(df: pd.DataFrame) -> go.Figure:
    fig = px.histogram(
        df,
        x="confidence",
        color="is_fraud",
        nbins=32,
        marginal="box",
        color_discrete_map={False: COLORS["green"], True: COLORS["red"]},
        labels={"confidence": "Prediction Confidence", "is_fraud": "Fraud"},
        title="Prediction Confidence Distribution",
    )
    fig.update_layout(height=380, paper_bgcolor="white", plot_bgcolor="white", bargap=0.05, margin=dict(l=20, r=20, t=50, b=25))
    return fig


def amount_chart(df: pd.DataFrame) -> go.Figure:
    fig = px.box(
        df,
        x="risk_level",
        y="amount",
        color="risk_level",
        points="outliers",
        color_discrete_map={"Safe": COLORS["green"], "Medium Risk": COLORS["yellow"], "High Risk": COLORS["red"]},
        title="Transaction Amount Distribution by Risk",
    )
    fig.update_layout(height=380, paper_bgcolor="white", plot_bgcolor="white", showlegend=False, margin=dict(l=20, r=20, t=50, b=25))
    return fig


def feature_importance_df(model: Any) -> pd.DataFrame:
    if model is not None and hasattr(model, "feature_importances_"):
        values = np.asarray(model.feature_importances_, dtype=float)
    else:
        rng = np.random.default_rng(7)
        values = rng.exponential(scale=0.9, size=len(FEATURE_COLUMNS))
        values[FEATURE_COLUMNS.index("Amount")] *= 1.8
        values[FEATURE_COLUMNS.index("Time")] *= 1.25
    values = values / values.sum()
    return pd.DataFrame({"feature": FEATURE_COLUMNS, "importance": values}).sort_values("importance", ascending=False)


def feature_importance_chart(model: Any) -> go.Figure:
    top = feature_importance_df(model).head(15).sort_values("importance")
    fig = go.Figure(
        go.Bar(
            x=top["importance"] * 100,
            y=top["feature"],
            orientation="h",
            marker=dict(color=top["importance"] * 100, colorscale="Bluered", line=dict(width=0)),
            hovertemplate="<b>%{y}</b><br>Importance: %{x:.2f}%<extra></extra>",
        )
    )
    fig.update_layout(
        title="Feature Importance",
        height=430,
        paper_bgcolor="white",
        plot_bgcolor="white",
        xaxis=dict(title="Importance (%)", gridcolor=COLORS["line"]),
        yaxis=dict(title=""),
        margin=dict(l=20, r=20, t=55, b=25),
    )
    return fig


def render_header() -> None:
    st.markdown(
        """
        <div class="hero">
            <h1>Financial Fraud Detection Command Center</h1>
            <p>AI-powered transaction scoring, risk monitoring, and fraud operations intelligence for banking teams.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar(model_status: str) -> Tuple[str, float, float, int, int]:
    with st.sidebar:
        st.markdown("## FraudOps")
        st.caption("Enterprise Monitoring Console")
        page = st.radio(
            "Navigation",
            ["Executive Overview", "Real-Time Prediction", "CSV Upload Prediction", "Fraud Analytics", "Advanced Analytics", "Prediction History", "Model Intelligence"],
            label_visibility="collapsed",
        )
        st.divider()
        st.markdown("### Model Status")
        if model_status == "loaded":
            st.success("Production model loaded")
        else:
            st.warning("Demo scoring active")
            st.caption("Install native model dependencies to enable production scoring.")
        st.caption(f"Model: `{MODEL_PATH.name}`")
        st.caption(f"Scaler: `{SCALER_PATH.name}`")
        st.divider()
        st.markdown("### Controls")
        alert_threshold = st.slider("Fraud alert threshold", 0.05, 0.95, 0.50, 0.05)
        confidence_threshold = st.slider("Minimum confidence", 0.50, 0.99, 0.70, 0.01)
        lookback_days = st.slider("Analytics lookback", 7, 90, 45, 1)
        batch_size = st.select_slider("CSV batch size", options=[500, 1000, 2500, 5000, 10000, 25000], value=5000)
        st.divider()
        st.caption("Risk colors: Green Safe | Yellow Medium Risk | Red High Risk")
    return page, alert_threshold, confidence_threshold, lookback_days, batch_size


def render_overview(history_df: pd.DataFrame) -> None:
    stats = kpis(history_df)
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        metric_card("Transactions", f"{stats['total']:,}", "monitored in current window", COLORS["blue"])
    with c2:
        metric_card("Frauds Detected", f"{stats['frauds']:,}", "flagged by AI scoring", COLORS["red"])
    with c3:
        metric_card("Fraud Rate", f"{stats['fraud_rate'] * 100:.2f}%", "portfolio exposure", COLORS["yellow"])
    with c4:
        metric_card("Avg Confidence", f"{stats['avg_confidence'] * 100:.1f}%", "prediction certainty", COLORS["green"])
    with c5:
        metric_card("Value At Risk", f"${stats['value_at_risk']:,.0f}", "blocked or reviewed value", COLORS["purple"])

    st.markdown("### Live Portfolio Intelligence")
    left, right = st.columns([1, 1.45])
    with left:
        st.plotly_chart(fraud_distribution_chart(history_df), use_container_width=True, config={"displayModeBar": False})
    with right:
        st.plotly_chart(risk_trend_chart(history_df), use_container_width=True, config={"displayModeBar": False})

    st.markdown("### Recent High-Risk Transactions")
    recent = history_df.sort_values("fraud_probability", ascending=False).head(12).copy()
    recent["Fraud Probability"] = (recent["fraud_probability"] * 100).map("{:.1f}%".format)
    recent["Confidence"] = (recent["confidence"] * 100).map("{:.1f}%".format)
    recent["Amount"] = recent["amount"].map("${:,.2f}".format)
    st.dataframe(
        recent[["timestamp", "transaction_id", "Amount", "merchant", "channel", "country", "risk_level", "Fraud Probability", "Confidence", "action"]],
        use_container_width=True,
        hide_index=True,
    )


def render_prediction(model: Any, scaler: Any, alert_threshold: float) -> None:
    st.markdown("### Real-Time Transaction Prediction")
    if model is None or scaler is None:
        st.info("Using demo scoring because the production model is not available in this environment.")

    template = st.selectbox(
        "Transaction preset",
        ["Low-value card purchase", "Large international wire", "Late-night e-commerce", "Normal grocery transaction", "Custom"],
    )

    defaults = sample_features(template)
    input_left, input_right = st.columns([1, 1])
    with input_left:
        st.markdown("#### Transaction Details")
        amount = st.number_input("Amount", min_value=0.0, value=float(defaults[-1]), step=10.0, format="%.2f")
        time_seconds = st.number_input("Time since day start, seconds", min_value=0, max_value=86400, value=int(defaults[0]), step=300)
        merchant = st.text_input("Merchant", value="Acme Payments")
        channel = st.selectbox("Channel", ["E-Commerce", "Card Present", "Wire", "ATM", "Mobile", "ACH"])

    with input_right:
        st.markdown("#### Model Features")
        randomize = st.button("Generate Random Feature Vector", use_container_width=True)
        if randomize:
            rng = np.random.default_rng()
            st.session_state.random_features = [float(time_seconds)] + list(rng.normal(0, 0.85, 28)) + [float(amount)]
        active_defaults = st.session_state.get("random_features", defaults)
        with st.expander("Edit PCA features V1-V28", expanded=False):
            pca_cols = st.columns(4)
            pca_values = []
            for idx in range(28):
                with pca_cols[idx % 4]:
                    pca_values.append(st.number_input(f"V{idx + 1}", value=float(active_defaults[idx + 1]), step=0.1, format="%.3f", key=f"v_{idx + 1}"))

    features = [float(time_seconds)] + [float(v) for v in pca_values] + [float(amount)]

    if st.button("Score Transaction Risk", type="primary", use_container_width=True):
        try:
            prediction = predict_transaction(features, model, scaler)
            prediction.update({"merchant": merchant, "channel": channel})
            add_prediction_to_history(prediction)
            st.session_state.latest_prediction = prediction
        except Exception as exc:
            st.error(f"Prediction failed: {exc}")
            return

    prediction = st.session_state.get("latest_prediction")
    if not prediction:
        st.info("Enter transaction details and score the transaction to see the fraud probability meter.")
        return

    label, color_key, action, recommendation = risk_profile(prediction["fraud_probability"])
    tile_color = COLORS[color_key]
    result_left, result_mid, result_right = st.columns([1.3, 0.9, 0.9])
    with result_left:
        st.plotly_chart(fraud_gauge(prediction["fraud_probability"]), use_container_width=True, config={"displayModeBar": False})
    with result_mid:
        st.markdown(
            f"""
            <div class="risk-tile" style="background: linear-gradient(135deg, {tile_color} 0%, #111827 135%);">
                <div class="label">Risk Indicator</div>
                <div class="value">{label}</div>
                <div>{risk_badge(prediction["fraud_probability"])}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with result_right:
        metric_card("Confidence", f"{prediction['confidence'] * 100:.1f}%", "model certainty", COLORS["green"])
        st.write("")
        metric_card("Action", action, "policy recommendation", tile_color)

    d1, d2, d3 = st.columns(3)
    d1.metric("Fraud Probability", f"{prediction['fraud_probability'] * 100:.2f}%")
    d2.metric("Legitimate Probability", f"{prediction['legitimate_probability'] * 100:.2f}%")
    d3.metric("Alert Threshold", f"{alert_threshold * 100:.0f}%", "breached" if prediction["fraud_probability"] >= alert_threshold else "not breached")
    st.markdown(f"**Recommendation:** {recommendation}")


def render_analytics(history_df: pd.DataFrame) -> None:
    st.markdown("### Fraud Analytics")
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(confidence_chart(history_df), use_container_width=True, config={"displayModeBar": False})
    with c2:
        st.plotly_chart(amount_chart(history_df), use_container_width=True, config={"displayModeBar": False})
    st.plotly_chart(risk_trend_chart(history_df), use_container_width=True, config={"displayModeBar": False})

    pivot = pd.pivot_table(
        history_df,
        values="transaction_id",
        index="channel",
        columns="risk_level",
        aggfunc="count",
        fill_value=0,
    ).reset_index()
    st.markdown("### Channel Risk Matrix")
    st.dataframe(pivot, use_container_width=True, hide_index=True)


def filtered_analytics_frame(history_df: pd.DataFrame) -> pd.DataFrame:
    """Render advanced filters and return the filtered analytics dataset."""
    df = history_df.copy()
    min_date = df["timestamp"].dt.date.min()
    max_date = df["timestamp"].dt.date.max()

    st.markdown("### Analytics Controls")
    f1, f2, f3, f4 = st.columns([1.1, 1.2, 1.2, 1.4])
    with f1:
        date_range = st.date_input("Date range", value=(min_date, max_date), min_value=min_date, max_value=max_date)
    with f2:
        selected_risks = st.multiselect("Risk filter", ["Safe", "Medium Risk", "High Risk"], default=["Safe", "Medium Risk", "High Risk"])
    with f3:
        selected_types = st.multiselect("Fraud type filter", sorted(df["fraud_type"].unique()), default=sorted(df["fraud_type"].unique()))
    with f4:
        selected_channels = st.multiselect("Channel filter", sorted(df["channel"].unique()), default=sorted(df["channel"].unique()))

    if isinstance(date_range, tuple) and len(date_range) == 2:
        start_date, end_date = date_range
        df = df[(df["timestamp"].dt.date >= start_date) & (df["timestamp"].dt.date <= end_date)]
    if selected_risks:
        df = df[df["risk_level"].isin(selected_risks)]
    if selected_types:
        df = df[df["fraud_type"].isin(selected_types)]
    if selected_channels:
        df = df[df["channel"].isin(selected_channels)]
    return df


def advanced_trend_chart(df: pd.DataFrame) -> go.Figure:
    trend = (
        df.assign(date=df["timestamp"].dt.date)
        .groupby("date")
        .agg(transactions=("transaction_id", "count"), frauds=("is_fraud", "sum"), fraud_rate=("is_fraud", "mean"), avg_probability=("fraud_probability", "mean"))
        .reset_index()
    )
    fig = go.Figure()
    fig.add_trace(go.Bar(x=trend["date"], y=trend["transactions"], name="Transactions", marker_color="rgba(37,99,235,.22)", yaxis="y2"))
    fig.add_trace(go.Scatter(x=trend["date"], y=trend["fraud_rate"] * 100, mode="lines+markers", name="Fraud Rate", line=dict(color=COLORS["red"], width=3)))
    fig.add_trace(go.Scatter(x=trend["date"], y=trend["avg_probability"] * 100, mode="lines", name="Avg Fraud Probability", line=dict(color=COLORS["yellow"], width=3, dash="dot")))
    fig.update_layout(
        title="Fraud Trends Over Time",
        height=420,
        hovermode="x unified",
        paper_bgcolor="white",
        plot_bgcolor="white",
        yaxis=dict(title="Risk / Fraud Rate (%)", gridcolor=COLORS["line"]),
        yaxis2=dict(title="Transaction Volume", overlaying="y", side="right", showgrid=False),
        legend=dict(orientation="h", y=1.08),
        margin=dict(l=20, r=20, t=60, b=25),
    )
    return fig


def fraud_heatmap(df: pd.DataFrame) -> go.Figure:
    ordered_days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    heat = (
        df.pivot_table(values="fraud_probability", index="day_name", columns="hour", aggfunc="mean")
        .reindex(ordered_days)
        .fillna(0)
    )
    fig = px.imshow(
        heat * 100,
        labels=dict(x="Hour of Day", y="Day", color="Avg Risk %"),
        color_continuous_scale=[[0, COLORS["green"]], [0.5, COLORS["yellow"]], [1, COLORS["red"]]],
        title="Fraud Heatmap by Day and Hour",
        aspect="auto",
    )
    fig.update_layout(height=390, paper_bgcolor="white", margin=dict(l=20, r=20, t=55, b=25))
    return fig


def risk_segmentation_chart(df: pd.DataFrame) -> go.Figure:
    segment = (
        df.groupby(["channel", "risk_level"])
        .agg(transactions=("transaction_id", "count"), value=("amount", "sum"))
        .reset_index()
    )
    fig = px.treemap(
        segment,
        path=["channel", "risk_level"],
        values="transactions",
        color="risk_level",
        color_discrete_map={"Safe": COLORS["green"], "Medium Risk": COLORS["yellow"], "High Risk": COLORS["red"]},
        hover_data={"value": ":$,.0f"},
        title="Risk Segmentation by Channel",
    )
    fig.update_layout(height=420, paper_bgcolor="white", margin=dict(l=10, r=10, t=50, b=10))
    return fig


def confidence_analysis_chart(df: pd.DataFrame) -> go.Figure:
    fig = px.scatter(
        df,
        x="fraud_probability",
        y="confidence",
        size="amount",
        color="risk_level",
        hover_data=["transaction_id", "channel", "fraud_type", "amount"],
        color_discrete_map={"Safe": COLORS["green"], "Medium Risk": COLORS["yellow"], "High Risk": COLORS["red"]},
        title="Prediction Confidence Analysis",
    )
    fig.update_layout(height=420, paper_bgcolor="white", plot_bgcolor="white", margin=dict(l=20, r=20, t=55, b=25))
    fig.update_xaxes(title="Fraud Probability", tickformat=".0%", gridcolor=COLORS["line"])
    fig.update_yaxes(title="Prediction Confidence", tickformat=".0%", gridcolor=COLORS["line"])
    return fig


def amount_analysis_chart(df: pd.DataFrame) -> go.Figure:
    fig = px.violin(
        df,
        x="risk_level",
        y="amount",
        color="risk_level",
        box=True,
        points="outliers",
        color_discrete_map={"Safe": COLORS["green"], "Medium Risk": COLORS["yellow"], "High Risk": COLORS["red"]},
        title="Transaction Amount Analysis by Risk Segment",
    )
    fig.update_layout(height=420, paper_bgcolor="white", plot_bgcolor="white", showlegend=False, margin=dict(l=20, r=20, t=55, b=25))
    return fig


def feature_correlation_chart(df: pd.DataFrame) -> go.Figure:
    corr_df = df[["amount", "fraud_probability", "confidence", "is_fraud", "hour"]].copy()
    corr_df["is_fraud"] = corr_df["is_fraud"].astype(int)
    corr = corr_df.corr(numeric_only=True)
    fig = px.imshow(
        corr,
        text_auto=".2f",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        title="Feature Correlation Analysis",
    )
    fig.update_layout(height=420, paper_bgcolor="white", margin=dict(l=20, r=20, t=55, b=25))
    return fig


def insight_panel(title: str, body: str, color: str) -> None:
    st.markdown(
        f"""
        <div class="section-card" style="border-left: 4px solid {color}; min-height: 126px;">
            <div class="metric-label">{title}</div>
            <div style="font-size: .95rem; color: {COLORS["text"]}; margin-top: .65rem; line-height: 1.45;">{body}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_advanced_analytics(history_df: pd.DataFrame) -> None:
    st.markdown("### Advanced Fraud Analytics")
    df = filtered_analytics_frame(history_df)

    if df.empty:
        st.warning("No transactions match the selected filters.")
        return

    stats = kpis(df)
    high_risk = int((df["risk_level"] == "High Risk").sum())
    avg_amount = float(df["amount"].mean())
    peak_hour = int(df.groupby("hour")["fraud_probability"].mean().idxmax())
    top_type = df[df["fraud_type"] != "Legitimate"]["fraud_type"].mode()
    top_type_label = top_type.iloc[0] if not top_type.empty else "No fraud type detected"

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("Filtered Transactions", f"{stats['total']:,}", "after active controls", COLORS["blue"])
    with c2:
        metric_card("Fraud Rate", f"{stats['fraud_rate'] * 100:.2f}%", "filtered portfolio", COLORS["red"])
    with c3:
        metric_card("High Risk Segments", f"{high_risk:,}", "transactions requiring action", COLORS["yellow"])
    with c4:
        metric_card("Avg Amount", f"${avg_amount:,.0f}", "filtered transaction value", COLORS["purple"])

    st.plotly_chart(advanced_trend_chart(df), use_container_width=True, config={"displayModeBar": True})
    h1, h2 = st.columns(2)
    with h1:
        st.plotly_chart(fraud_heatmap(df), use_container_width=True, config={"displayModeBar": True})
    with h2:
        st.plotly_chart(risk_segmentation_chart(df), use_container_width=True, config={"displayModeBar": True})

    a1, a2 = st.columns(2)
    with a1:
        st.plotly_chart(amount_analysis_chart(df), use_container_width=True, config={"displayModeBar": True})
    with a2:
        st.plotly_chart(confidence_analysis_chart(df), use_container_width=True, config={"displayModeBar": True})

    st.plotly_chart(feature_correlation_chart(df), use_container_width=True, config={"displayModeBar": True})

    st.markdown("### Insights and Interpretation")
    i1, i2, i3 = st.columns(3)
    with i1:
        insight_panel("Temporal Risk", f"Peak average fraud probability occurs around hour {peak_hour:02d}:00. Prioritize monitoring capacity around that window.", COLORS["red"])
    with i2:
        insight_panel("Dominant Fraud Pattern", f"The most common non-legitimate fraud type in the selected slice is {top_type_label}. Use this to tune rules and analyst playbooks.", COLORS["yellow"])
    with i3:
        confidence_gap = float(df.loc[df["is_fraud"], "confidence"].mean() - df.loc[~df["is_fraud"], "confidence"].mean()) if df["is_fraud"].any() and (~df["is_fraud"]).any() else 0.0
        insight_panel("Confidence Signal", f"Fraud versus safe confidence gap is {confidence_gap * 100:.1f} percentage points. Low gaps indicate rows needing manual review.", COLORS["blue"])

    st.markdown("### Analyst Drilldown")
    drilldown = df.sort_values(["fraud_probability", "amount"], ascending=False).head(100).copy()
    drilldown["Fraud Probability"] = (drilldown["fraud_probability"] * 100).map("{:.2f}%".format)
    drilldown["Confidence"] = (drilldown["confidence"] * 100).map("{:.2f}%".format)
    drilldown["Amount"] = drilldown["amount"].map("${:,.2f}".format)
    st.dataframe(
        drilldown[["timestamp", "transaction_id", "Amount", "channel", "country", "fraud_type", "risk_level", "Fraud Probability", "Confidence", "action"]],
        use_container_width=True,
        hide_index=True,
    )


def render_history(history_df: pd.DataFrame) -> None:
    st.markdown("### Prediction History")
    session_df = session_history_df()
    source = st.radio("History source", ["Session predictions", "Portfolio monitoring stream"], horizontal=True)
    df = session_df if source == "Session predictions" else history_df

    if df.empty:
        st.info("No session predictions yet. Score a transaction to populate this table.")
        return

    search = st.text_input("Search transaction, merchant, channel, or risk")
    risk_filter = st.multiselect("Risk filter", ["Safe", "Medium Risk", "High Risk"], default=["Safe", "Medium Risk", "High Risk"])
    display = df.copy()
    if risk_filter:
        display = display[display["risk_level"].isin(risk_filter)]
    if search:
        haystack = display.astype(str).agg(" ".join, axis=1).str.lower()
        display = display[haystack.str.contains(search.lower(), regex=False)]

    display["Fraud Probability"] = (display["fraud_probability"] * 100).map("{:.2f}%".format)
    display["Confidence"] = (display["confidence"] * 100).map("{:.2f}%".format)
    display["Amount"] = display["amount"].map("${:,.2f}".format)
    columns = [col for col in ["timestamp", "transaction_id", "Amount", "merchant", "channel", "risk_level", "Fraud Probability", "Confidence", "action"] if col in display.columns]
    st.dataframe(display[columns], use_container_width=True, hide_index=True)


def csv_risk_distribution_chart(df: pd.DataFrame) -> go.Figure:
    counts = df["Risk Level"].value_counts().reindex(["Safe", "Medium Risk", "High Risk"], fill_value=0).reset_index()
    counts.columns = ["Risk Level", "Transactions"]
    fig = px.bar(
        counts,
        x="Risk Level",
        y="Transactions",
        color="Risk Level",
        color_discrete_map={"Safe": COLORS["green"], "Medium Risk": COLORS["yellow"], "High Risk": COLORS["red"]},
        title="Risk Distribution",
    )
    fig.update_layout(height=340, paper_bgcolor="white", plot_bgcolor="white", showlegend=False, margin=dict(l=20, r=20, t=50, b=25))
    return fig


def csv_fraud_pie_chart(df: pd.DataFrame) -> go.Figure:
    counts = df["Prediction"].value_counts().reindex(["Legit", "Fraud"], fill_value=0).reset_index()
    counts.columns = ["Prediction", "Transactions"]
    fig = px.pie(
        counts,
        names="Prediction",
        values="Transactions",
        hole=0.58,
        color="Prediction",
        color_discrete_map={"Legit": COLORS["green"], "Fraud": COLORS["red"]},
        title="Fraud vs Legit",
    )
    fig.update_traces(textinfo="percent+label", hovertemplate="%{label}<br>%{value} rows<extra></extra>")
    fig.update_layout(height=340, paper_bgcolor="white", margin=dict(l=20, r=20, t=50, b=25))
    return fig


def csv_probability_histogram(df: pd.DataFrame) -> go.Figure:
    fig = px.histogram(
        df,
        x="Fraud Probability",
        color="Risk Level",
        nbins=40,
        color_discrete_map={"Safe": COLORS["green"], "Medium Risk": COLORS["yellow"], "High Risk": COLORS["red"]},
        title="Fraud Probability Histogram",
    )
    fig.update_layout(height=360, paper_bgcolor="white", plot_bgcolor="white", bargap=0.04, margin=dict(l=20, r=20, t=50, b=25))
    return fig


def dataframe_to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8")


def render_csv_upload(model: Any, scaler: Any, model_status: str, chunk_size: int) -> None:
    st.markdown("### CSV Upload Prediction")
    st.caption("Upload a transaction CSV with Time, V1-V28, and Amount. Column names are matched intelligently and extra business columns are preserved.")

    if model is None or scaler is None:
        st.info("Using demo scoring for uploaded CSV predictions because the production model is not available in this environment.")

    upload_col, guide_col = st.columns([1.2, 0.8])
    with upload_col:
        uploaded_file = st.file_uploader("Upload transactions CSV", type=["csv"], accept_multiple_files=False)
    with guide_col:
        st.markdown("#### Required model features")
        st.code("Time, V1, V2, ... V28, Amount", language="text")
        st.caption("Aliases such as transaction_amount, v_1, and time_seconds are automatically mapped.")

    if uploaded_file is None:
        st.info("Upload a CSV to preview, validate, score, analyze, filter, and export batch fraud predictions.")
        return

    try:
        raw_bytes = uploaded_file.getvalue()
        if not raw_bytes:
            st.error("The uploaded CSV is empty.")
            return
        uploaded_df = pd.read_csv(io.BytesIO(raw_bytes))
    except Exception as exc:
        st.error(f"Invalid CSV file: {exc}")
        return

    if uploaded_df.empty:
        st.error("The uploaded CSV contains headers but no transaction rows.")
        return

    st.markdown("#### Dataset Preview")
    st.dataframe(uploaded_df.head(50), use_container_width=True, hide_index=True)

    validation = detect_feature_columns(uploaded_df)
    if validation.ok:
        st.success("CSV validation passed. Required model features were mapped successfully.")
        with st.expander("Detected feature mapping", expanded=False):
            st.dataframe(pd.DataFrame({"Model Feature": list(validation.feature_map.keys()), "CSV Column": list(validation.feature_map.values())}), use_container_width=True, hide_index=True)
    else:
        st.error("Missing required model features.")
        st.warning(", ".join(validation.missing_features))
        st.stop()

    process_button = st.button("Run Batch Fraud Prediction", type="primary", use_container_width=True)
    if process_button:
        progress = st.progress(0, text="Validating and preprocessing uploaded transactions...")
        try:
            progress.progress(25, text="Handling missing values and mapping model features...")
            processed = process_uploaded_dataframe(uploaded_df, model, scaler, chunk_size=chunk_size)
            progress.progress(75, text="Generating predictions, risk levels, and confidence explanations...")
            st.session_state.csv_prediction_result = processed
            progress.progress(100, text="Batch prediction complete.")
        except Exception as exc:
            progress.empty()
            st.error(f"Batch prediction failed: {exc}")
            return

    processed = st.session_state.get("csv_prediction_result")
    if not processed:
        return

    result_df = processed["data"].copy()
    summary = processed["summary"]
    warnings = processed["warnings"]

    if warnings:
        with st.expander("Preprocessing warnings", expanded=False):
            for warning in warnings[:40]:
                st.warning(warning)
            if len(warnings) > 40:
                st.caption(f"{len(warnings) - 40} additional warnings omitted from display.")

    st.markdown("#### Batch Summary")
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        metric_card("Total Fraud Transactions", f"{summary['total_fraud_transactions']:,}", "Prediction = Fraud", COLORS["red"])
    with k2:
        metric_card("Total Safe Transactions", f"{summary['total_safe_transactions']:,}", "Risk Level = Safe", COLORS["green"])
    with k3:
        metric_card("Fraud Percentage", f"{summary['fraud_percentage']:.2f}%", "fraud rows / total rows", COLORS["yellow"])
    with k4:
        metric_card("High Risk Count", f"{summary['high_risk_count']:,}", "Risk Level = High Risk", COLORS["red"])

    st.markdown("#### Batch Analytics")
    chart_a, chart_b = st.columns(2)
    with chart_a:
        st.plotly_chart(csv_fraud_pie_chart(result_df), use_container_width=True, config={"displayModeBar": False})
    with chart_b:
        st.plotly_chart(csv_risk_distribution_chart(result_df), use_container_width=True, config={"displayModeBar": False})
    st.plotly_chart(csv_probability_histogram(result_df), use_container_width=True, config={"displayModeBar": False})

    st.markdown("#### Transaction Risk Table")
    filter_col1, filter_col2, filter_col3 = st.columns([0.7, 1, 1.3])
    with filter_col1:
        fraud_only = st.checkbox("Fraud only")
    with filter_col2:
        selected_risks = st.multiselect("Risk level", ["Safe", "Medium Risk", "High Risk"], default=["Safe", "Medium Risk", "High Risk"])
    with filter_col3:
        search = st.text_input("Search transactions")

    filtered = result_df.copy()
    if fraud_only:
        filtered = filtered[filtered["Prediction"] == "Fraud"]
    if selected_risks:
        filtered = filtered[filtered["Risk Level"].isin(selected_risks)]
    if search:
        haystack = filtered.astype(str).agg(" ".join, axis=1).str.lower()
        filtered = filtered[haystack.str.contains(search.lower(), regex=False)]

    display = filtered.copy()
    display["Fraud Probability"] = (display["Fraud Probability"] * 100).map("{:.2f}%".format)
    display["Confidence"] = (display["Confidence"] * 100).map("{:.2f}%".format)
    st.dataframe(display, use_container_width=True, hide_index=True)

    st.markdown("#### Export")
    fraud_df = result_df[result_df["Prediction"] == "Fraud"]
    dl1, dl2 = st.columns(2)
    with dl1:
        st.download_button(
            "Download Predicted CSV",
            data=dataframe_to_csv_bytes(result_df),
            file_name=f"fraud_predictions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with dl2:
        st.download_button(
            "Download Fraud-Only CSV",
            data=dataframe_to_csv_bytes(fraud_df),
            file_name=f"fraud_only_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            use_container_width=True,
            disabled=fraud_df.empty,
        )


def render_model_intelligence(model: Any, model_status: str, confidence_threshold: float) -> None:
    st.markdown("### Model Intelligence")
    m1, m2, m3 = st.columns(3)
    with m1:
        metric_card("Artifact Status", "Loaded" if model_status == "loaded" else "Demo Mode", "root-level model artifacts", COLORS["green"] if model_status == "loaded" else COLORS["yellow"])
    with m2:
        metric_card("Features", "30", "Time, V1-V28, Amount", COLORS["blue"])
    with m3:
        metric_card("Confidence Floor", f"{confidence_threshold * 100:.0f}%", "sidebar operating threshold", COLORS["purple"])

    st.plotly_chart(feature_importance_chart(model), use_container_width=True, config={"displayModeBar": False})
    details = {
        "model_path": str(MODEL_PATH),
        "scaler_path": str(SCALER_PATH),
        "model_type": type(model).__name__ if model is not None else "Demo scorer",
        "feature_order": FEATURE_COLUMNS,
    }
    st.json(details)


def main() -> None:
    apply_css()
    model, scaler, model_status = load_artifacts()
    page, alert_threshold, confidence_threshold, lookback_days, batch_size = render_sidebar(model_status)
    history_df = generate_history(days=lookback_days)

    render_header()
    if page == "Executive Overview":
        render_overview(history_df)
    elif page == "Real-Time Prediction":
        render_prediction(model, scaler, alert_threshold)
    elif page == "CSV Upload Prediction":
        render_csv_upload(model, scaler, model_status, batch_size)
    elif page == "Fraud Analytics":
        render_analytics(history_df)
    elif page == "Advanced Analytics":
        render_advanced_analytics(history_df)
    elif page == "Prediction History":
        render_history(history_df)
    else:
        render_model_intelligence(model, model_status, confidence_threshold)


if __name__ == "__main__":
    main()
