"""
Fraud Detection System - Core Module
This package contains the core business logic for fraud detection.
"""

__version__ = "1.0.0"
__author__ = "AI/ML Engineering Team"

from src.logger_config import setup_logger
from src.model_loader import ModelLoader
from src.predictor import FraudPredictor

__all__ = ["ModelLoader", "FraudPredictor", "setup_logger"]
