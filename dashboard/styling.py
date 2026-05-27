"""
Fraud Detection Dashboard - Styling Module
CSS and styling utilities for premium fintech UI
"""

import streamlit as st

def apply_custom_styling():
    """Apply custom CSS styling to the dashboard."""
    
    custom_css = """
    <style>
    /* Root styles */
    :root {
        --primary-color: #3498db;
        --secondary-color: #2c3e50;
        --safe-color: #2ecc71;
        --warning-color: #f39c12;
        --danger-color: #e74c3c;
        --background-light: #ecf0f1;
        --text-dark: #2c3e50;
        --text-light: #7f8c8d;
        --border-color: #bdc3c7;
        --shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
        --shadow-lg: 0 4px 16px rgba(0, 0, 0, 0.15);
    }
    
    /* Main container */
    .main {
        background-color: #f5f7fa;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
    }
    
    /* Header styling */
    h1, h2, h3 {
        color: var(--secondary-color);
        font-weight: 700;
        letter-spacing: -0.5px;
    }
    
    /* KPI Card Container */
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: var(--shadow);
        border-left: 4px solid var(--primary-color);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: var(--shadow-lg);
    }
    
    .metric-label {
        font-size: 0.875rem;
        color: var(--text-light);
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 0.5rem;
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        color: var(--secondary-color);
        margin: 0.5rem 0;
    }
    
    .metric-delta {
        font-size: 0.875rem;
        margin-top: 0.5rem;
    }
    
    .metric-delta.positive {
        color: var(--safe-color);
    }
    
    .metric-delta.negative {
        color: var(--danger-color);
    }
    
    /* Risk Indicator */
    .risk-indicator {
        display: flex;
        align-items: center;
        justify-content: center;
        padding: 2rem;
        border-radius: 12px;
        background: white;
        box-shadow: var(--shadow);
    }
    
    .risk-circle {
        width: 180px;
        height: 180px;
        border-radius: 50%;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        color: white;
        font-weight: bold;
        font-size: 1.5rem;
        box-shadow: inset 0 2px 8px rgba(0, 0, 0, 0.1);
    }
    
    .risk-circle.safe {
        background: linear-gradient(135deg, #2ecc71 0%, #27ae60 100%);
    }
    
    .risk-circle.medium {
        background: linear-gradient(135deg, #f39c12 0%, #e67e22 100%);
    }
    
    .risk-circle.high {
        background: linear-gradient(135deg, #e74c3c 0%, #c0392b 100%);
    }
    
    .risk-label {
        font-size: 0.75rem;
        opacity: 0.9;
        margin-top: 0.5rem;
    }
    
    /* Chart container */
    .chart-container {
        background: white;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: var(--shadow);
        margin-bottom: 1.5rem;
    }
    
    .chart-title {
        font-size: 1.25rem;
        font-weight: 600;
        color: var(--secondary-color);
        margin-bottom: 1rem;
    }
    
    /* Table styling */
    table {
        width: 100%;
        border-collapse: collapse;
        margin-top: 1rem;
    }
    
    thead {
        background-color: var(--background-light);
    }
    
    th {
        padding: 0.75rem;
        text-align: left;
        font-weight: 600;
        color: var(--secondary-color);
        border-bottom: 2px solid var(--border-color);
    }
    
    td {
        padding: 0.75rem;
        border-bottom: 1px solid var(--border-color);
        color: var(--text-dark);
    }
    
    tbody tr:hover {
        background-color: var(--background-light);
    }
    
    /* Status badges */
    .status-safe {
        background-color: #d5f4e6;
        color: #27ae60;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-weight: 500;
        font-size: 0.875rem;
        display: inline-block;
    }
    
    .status-warning {
        background-color: #fdeeba;
        color: #c87f0a;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-weight: 500;
        font-size: 0.875rem;
        display: inline-block;
    }
    
    .status-danger {
        background-color: #f8d7da;
        color: #721c24;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-weight: 500;
        font-size: 0.875rem;
        display: inline-block;
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(135deg, #3498db 0%, #2980b9 100%);
        color: white;
        border: none;
        padding: 0.75rem 1.5rem;
        border-radius: 8px;
        font-weight: 600;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
        width: 100%;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(52, 152, 219, 0.3);
    }
    
    /* Input styling */
    .stNumberInput, .stSlider, .stSelectbox, .stTextInput {
        margin-bottom: 1rem;
    }
    
    .stSelectbox > div[role="listbox"] {
        border-radius: 8px;
    }
    
    /* Expander styling */
    .streamlit-expanderHeader {
        background-color: var(--background-light);
        border-radius: 8px;
    }
    
    /* Success/Error messages */
    .stSuccess {
        background-color: #d5f4e6;
        border-left: 4px solid var(--safe-color);
    }
    
    .stError {
        background-color: #f8d7da;
        border-left: 4px solid var(--danger-color);
    }
    
    .stWarning {
        background-color: #fdeeba;
        border-left: 4px solid var(--warning-color);
    }
    
    /* Text styling */
    .metric-trend {
        font-size: 0.875rem;
        font-weight: 500;
        margin-top: 0.5rem;
    }
    
    /* Confidence bar */
    .confidence-bar {
        height: 8px;
        background-color: var(--background-light);
        border-radius: 4px;
        overflow: hidden;
        margin-top: 0.5rem;
    }
    
    .confidence-fill {
        height: 100%;
        background: linear-gradient(90deg, #2ecc71 0%, #27ae60 100%);
        border-radius: 4px;
        transition: width 0.3s ease;
    }
    
    /* Header banner */
    .header-banner {
        background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
        color: white;
        padding: 2rem 1.5rem;
        border-radius: 12px;
        margin-bottom: 2rem;
        box-shadow: var(--shadow-lg);
    }
    
    .header-title {
        font-size: 2.5rem;
        font-weight: 700;
        margin: 0;
        margin-bottom: 0.5rem;
    }
    
    .header-subtitle {
        font-size: 1rem;
        opacity: 0.9;
        margin: 0;
    }
    
    /* Responsive design */
    @media (max-width: 768px) {
        .metric-value {
            font-size: 1.5rem;
        }
        
        .header-title {
            font-size: 1.75rem;
        }
        
        .risk-circle {
            width: 120px;
            height: 120px;
            font-size: 1rem;
        }
    }
    
    /* Loading animation */
    @keyframes pulse {
        0%, 100% {
            opacity: 1;
        }
        50% {
            opacity: 0.5;
        }
    }
    
    .loading {
        animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
    }
    
    /* Scrollbar styling */
    ::-webkit-scrollbar {
        width: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: var(--background-light);
    }
    
    ::-webkit-scrollbar-thumb {
        background: var(--border-color);
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: var(--text-light);
    }
    </style>
    """
    
    st.markdown(custom_css, unsafe_allow_html=True)


def get_color_for_risk(risk_level: str) -> str:
    """Get color for risk level."""
    colors = {
        "safe": "#2ecc71",
        "medium": "#f39c12",
        "high": "#e74c3c",
    }
    return colors.get(risk_level, "#3498db")


def create_metric_card(label: str, value: str, delta: str = None, color: str = None) -> str:
    """Create HTML for a metric card."""
    delta_class = ""
    delta_html = ""
    
    if delta:
        if delta.startswith("+"):
            delta_class = "positive"
        else:
            delta_class = "negative"
        delta_html = f'<div class="metric-delta {delta_class}">↑ {delta}</div>'
    
    border_color = color if color else "#3498db"
    
    html = f"""
    <div class="metric-card" style="border-left-color: {border_color};">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        {delta_html}
    </div>
    """
    
    return html
