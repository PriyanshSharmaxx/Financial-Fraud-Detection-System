"""
Configuration Module
Manages all application settings and constants.
Production-ready configuration with environment variable support.
"""

import os
from pathlib import Path

# Base directories
BASE_DIR = Path(__file__).parent.parent
MODEL_DIR = BASE_DIR / "models"
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = BASE_DIR / "logs"
ASSETS_DIR = BASE_DIR / "assets"

# Model configurations
MODEL_CONFIG = {
    "model_path": str(BASE_DIR / "fraud_model.pkl"),
    "scaler_path": str(BASE_DIR / "scaler.pkl"),
    "model_type": "RandomForest",
    "version": "1.0.0",
}

# API Configuration
API_CONFIG = {
    "host": os.getenv("API_HOST", "0.0.0.0"),
    "port": int(os.getenv("API_PORT", 8000)),
    "debug": os.getenv("DEBUG", "False").lower() == "true",
    "workers": int(os.getenv("WORKERS", 4)),
}

# Dashboard Configuration
DASHBOARD_CONFIG = {
    "page_title": "Fraud Detection Dashboard",
    "layout": "wide",
    "initial_sidebar_state": "expanded",
}

# Logging Configuration
LOG_CONFIG = {
    "log_level": os.getenv("LOG_LEVEL", "INFO"),
    "log_file": str(LOGS_DIR / "fraud_detection.log"),
    "max_bytes": 10485760,  # 10MB
    "backup_count": 5,
}

# Data Configuration
DATA_CONFIG = {
    "test_size": 0.2,
    "random_state": 42,
    "feature_columns": [
        "Time",
        "V1",
        "V2",
        "V3",
        "V4",
        "V5",
        "V6",
        "V7",
        "V8",
        "V9",
        "V10",
        "V11",
        "V12",
        "V13",
        "V14",
        "V15",
        "V16",
        "V17",
        "V18",
        "V19",
        "V20",
        "V21",
        "V22",
        "V23",
        "V24",
        "V25",
        "V26",
        "V27",
        "V28",
        "Amount",
    ],
    "target_column": "Class",
}

# Prediction Configuration
PREDICTION_CONFIG = {
    "fraud_threshold": 0.5,
    "confidence_threshold": 0.7,
    "batch_size": 32,
}

# Feature Scaling Configuration
SCALING_CONFIG = {
    "scale_amount": True,
    "scale_time": True,
    "method": "StandardScaler",
}

# Performance Configuration
PERFORMANCE_CONFIG = {
    "max_workers": 4,
    "cache_enabled": True,
    "cache_ttl": 3600,  # 1 hour
}

# Security Configuration
SECURITY_CONFIG = {
    "cors_origins": ["*"],
    "allowed_hosts": ["localhost", "127.0.0.1"],
    "api_key_required": False,
}

# Monitoring Configuration
MONITORING_CONFIG = {
    "enable_metrics": True,
    "metrics_port": 9090,
    "enable_tracing": False,
}


class Settings:
    """
    Application settings class for easy access to all configurations.
    Can be extended for environment-specific settings.
    """

    def __init__(self):
        self.base_dir = BASE_DIR
        self.model_dir = MODEL_DIR
        self.data_dir = DATA_DIR
        self.logs_dir = LOGS_DIR
        self.assets_dir = ASSETS_DIR
        self.model = MODEL_CONFIG
        self.api = API_CONFIG
        self.dashboard = DASHBOARD_CONFIG
        self.logging = LOG_CONFIG
        self.data = DATA_CONFIG
        self.prediction = PREDICTION_CONFIG
        self.scaling = SCALING_CONFIG
        self.performance = PERFORMANCE_CONFIG
        self.security = SECURITY_CONFIG
        self.monitoring = MONITORING_CONFIG

    def __repr__(self):
        return f"<Settings: base_dir={self.base_dir}>"


# Global settings instance
settings = Settings()
