"""
Fraud Detection Dashboard - Utility Module
Helper functions and components for the dashboard
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Any
import pickle
from pathlib import Path
import json

# Color scheme for fraud detection
COLOR_SCHEME = {
    "safe": "#2ecc71",        # Green
    "medium": "#f39c12",      # Yellow/Orange
    "high": "#e74c3c",        # Red
    "primary": "#3498db",     # Blue
    "secondary": "#2c3e50",   # Dark blue
    "background": "#ecf0f1",  # Light gray
    "text": "#2c3e50",        # Dark text
}

# Risk levels
RISK_LEVELS = {
    0.3: ("Low Risk", "safe"),
    0.6: ("Medium Risk", "medium"),
    1.0: ("High Risk", "high"),
}


def get_risk_level(fraud_probability: float) -> Tuple[str, str]:
    """
    Determine risk level from fraud probability.
    
    Args:
        fraud_probability: Fraud probability (0-1)
    
    Returns:
        Tuple of (risk_label, color_key)
    """
    if fraud_probability < 0.3:
        return ("Low Risk", "safe")
    elif fraud_probability < 0.6:
        return ("Medium Risk", "medium")
    else:
        return ("High Risk", "high")


def format_currency(value: float) -> str:
    """Format value as currency."""
    return f"${value:,.2f}"


def format_percentage(value: float) -> str:
    """Format value as percentage."""
    return f"{value*100:.2f}%"


def load_models(model_path: str, scaler_path: str) -> Tuple[Any, Any]:
    """
    Load ML models from pickle files.
    
    Args:
        model_path: Path to fraud model
        scaler_path: Path to feature scaler
    
    Returns:
        Tuple of (model, scaler)
    """
    try:
        with open(model_path, 'rb') as f:
            model = pickle.load(f)
        
        with open(scaler_path, 'rb') as f:
            scaler = pickle.load(f)
        
        return model, scaler
    except Exception as e:
        print(f"Error loading models: {e}")
        return None, None


def generate_sample_transaction() -> Dict:
    """Generate a sample transaction for local UI development."""
    np.random.seed(datetime.now().second)
    
    features = np.random.randn(30) * 0.5
    
    return {
        "transaction_id": f"TXN_{np.random.randint(100000, 999999)}",
        "amount": np.random.uniform(10, 500),
        "time": datetime.now(),
        "merchant": np.random.choice(["Amazon", "Walmart", "Target", "Home Depot", "Best Buy", "Costco"]),
        "features": features,
        "country": np.random.choice(["USA", "Canada", "UK", "Germany", "France"]),
    }


def generate_prediction_history(days: int = 30) -> pd.DataFrame:
    """
    Generate sample prediction history.
    
    Args:
        days: Number of days of history
    
    Returns:
        DataFrame with prediction history
    """
    data = []
    
    for i in range(days * 50):  # ~50 transactions per day
        timestamp = datetime.now() - timedelta(days=np.random.randint(0, days))
        
        fraud_prob = np.random.beta(2, 5)  # More legitimate than fraudulent
        is_fraud = fraud_prob > 0.5
        
        data.append({
            "timestamp": timestamp,
            "transaction_id": f"TXN_{np.random.randint(100000, 999999)}",
            "amount": np.random.lognormal(3, 1.5),
            "fraud_probability": fraud_prob,
            "is_fraud": is_fraud,
            "confidence": np.random.uniform(0.7, 0.99),
            "merchant": np.random.choice(["Amazon", "Walmart", "Target", "Home Depot", "Best Buy"]),
        })
    
    return pd.DataFrame(data).sort_values("timestamp", ascending=False)


def generate_daily_stats(days: int = 30) -> pd.DataFrame:
    """
    Generate daily fraud statistics.
    
    Args:
        days: Number of days
    
    Returns:
        DataFrame with daily stats
    """
    dates = pd.date_range(end=datetime.now(), periods=days, freq='D')
    data = []
    
    for date in dates:
        daily_transactions = np.random.randint(80, 200)
        daily_frauds = np.random.randint(0, int(daily_transactions * 0.05))
        
        data.append({
            "date": date,
            "transactions": daily_transactions,
            "frauds": daily_frauds,
            "fraud_rate": daily_frauds / daily_transactions if daily_transactions > 0 else 0,
            "avg_confidence": np.random.uniform(0.85, 0.95),
        })
    
    return pd.DataFrame(data)


def calculate_feature_importance() -> pd.DataFrame:
    """
    Get feature importance (simulated).
    
    Returns:
        DataFrame with feature importance
    """
    feature_names = [f"V{i}" for i in range(1, 29)] + ["Time", "Amount"]
    importance = np.random.exponential(0.5, 30)
    importance = importance / importance.sum()  # Normalize
    
    return pd.DataFrame({
        "feature": feature_names,
        "importance": importance
    }).sort_values("importance", ascending=False)


def get_kpi_metrics(predictions_df: pd.DataFrame) -> Dict[str, Any]:
    """
    Calculate KPI metrics from predictions.
    
    Args:
        predictions_df: DataFrame with predictions
    
    Returns:
        Dictionary with KPI metrics
    """
    total_transactions = len(predictions_df)
    frauds_detected = predictions_df['is_fraud'].sum()
    fraud_rate = (frauds_detected / total_transactions * 100) if total_transactions > 0 else 0
    avg_confidence = predictions_df['confidence'].mean()
    
    return {
        "total_transactions": total_transactions,
        "frauds_detected": frauds_detected,
        "fraud_rate": fraud_rate,
        "avg_confidence": avg_confidence,
        "legitimate_transactions": total_transactions - frauds_detected,
    }


def format_transaction_display(transaction: Dict) -> Dict:
    """Format transaction for display."""
    return {
        "Transaction ID": transaction.get("transaction_id"),
        "Amount": format_currency(transaction.get("amount", 0)),
        "Merchant": transaction.get("merchant"),
        "Country": transaction.get("country"),
        "Time": transaction.get("time"),
    }


class PredictionCache:
    """Cache for recent predictions."""
    
    def __init__(self, max_size: int = 100):
        self.cache = []
        self.max_size = max_size
    
    def add(self, prediction: Dict) -> None:
        """Add a prediction to cache."""
        self.cache.insert(0, {**prediction, "timestamp": datetime.now()})
        if len(self.cache) > self.max_size:
            self.cache = self.cache[:self.max_size]
    
    def get_all(self) -> List[Dict]:
        """Get all cached predictions."""
        return self.cache
    
    def get_recent(self, limit: int = 10) -> List[Dict]:
        """Get recent predictions."""
        return self.cache[:limit]
    
    def clear(self) -> None:
        """Clear cache."""
        self.cache = []


# Predefined transaction examples for testing
SAMPLE_TRANSACTIONS = [
    {
        "transaction_id": "TXN_001",
        "amount": 49.99,
        "time": datetime.now(),
        "merchant": "Amazon",
        "country": "USA",
        "description": "Books and electronics purchase"
    },
    {
        "transaction_id": "TXN_002",
        "amount": 2500.00,
        "time": datetime.now() - timedelta(hours=2),
        "merchant": "Unknown Merchant",
        "country": "Nigeria",
        "description": "International wire transfer - SUSPICIOUS"
    },
    {
        "transaction_id": "TXN_003",
        "amount": 125.50,
        "time": datetime.now() - timedelta(hours=4),
        "merchant": "Costco",
        "country": "USA",
        "description": "Grocery store purchase"
    },
]
