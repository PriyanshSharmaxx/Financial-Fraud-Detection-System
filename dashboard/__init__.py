"""
Dashboard configuration and utilities
"""

import streamlit as st

# Dashboard-specific configuration
DASHBOARD_PAGES = {
    "Dashboard": "📈",
    "Single Prediction": "🎯",
    "Batch Prediction": "📦",
    "Analytics": "📊",
    "Model Info": "ℹ️",
}

def configure_page():
    """Configure Streamlit page settings."""
    st.set_page_config(
        page_title="Fraud Detection System",
        page_icon="🔐",
        layout="wide",
        initial_sidebar_state="expanded",
    )
