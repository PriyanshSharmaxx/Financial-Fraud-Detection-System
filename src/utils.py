"""
Utility Module
Provides helper functions for data processing, validation, and common operations.
"""

import logging
from datetime import datetime
from typing import Dict, List

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


class DataValidator:
    """Validates input data for predictions."""

    @staticmethod
    def validate_features(features: List[float], expected_count: int = 30) -> bool:
        """
        Validate feature list.

        Args:
            features: List of feature values
            expected_count: Expected number of features

        Returns:
            True if valid, False otherwise
        """
        if not isinstance(features, (list, np.ndarray)):
            logger.error("Features must be a list or numpy array")
            return False

        if len(features) != expected_count:
            logger.error(f"Expected {expected_count} features, got {len(features)}")
            return False

        # Check for NaN or Inf values
        if any(np.isnan(f) or np.isinf(f) for f in features):
            logger.error("Features contain NaN or Inf values")
            return False

        return True

    @staticmethod
    def validate_dataframe(df: pd.DataFrame, required_columns: List[str]) -> bool:
        """
        Validate DataFrame structure.

        Args:
            df: DataFrame to validate
            required_columns: List of required column names

        Returns:
            True if valid, False otherwise
        """
        if not isinstance(df, pd.DataFrame):
            logger.error("Input must be a pandas DataFrame")
            return False

        missing_columns = set(required_columns) - set(df.columns)
        if missing_columns:
            logger.error(f"Missing columns: {missing_columns}")
            return False

        if df.isnull().any().any():
            logger.warning("DataFrame contains null values")

        return True


class FeatureProcessor:
    """Processes and transforms features for model input."""

    @staticmethod
    def normalize_amount(amount: float, min_val: float = 0.0, max_val: float = 25000.0) -> float:
        """
        Normalize transaction amount to [0, 1] range.

        Args:
            amount: Transaction amount
            min_val: Minimum expected amount
            max_val: Maximum expected amount

        Returns:
            Normalized amount
        """
        if max_val <= min_val:
            return 0.0

        normalized = (amount - min_val) / (max_val - min_val)
        return np.clip(normalized, 0, 1)

    @staticmethod
    def normalize_time(time_seconds: int, max_seconds: int = 86400) -> float:
        """
        Normalize transaction time to [0, 1] range.

        Args:
            time_seconds: Time in seconds since start of day
            max_seconds: Maximum seconds in a day

        Returns:
            Normalized time
        """
        return np.clip(time_seconds / max_seconds, 0, 1)

    @staticmethod
    def scale_to_range(
        value: float,
        original_min: float,
        original_max: float,
        target_min: float = 0,
        target_max: float = 1,
    ) -> float:
        """
        Scale value from one range to another.

        Args:
            value: Value to scale
            original_min: Original range minimum
            original_max: Original range maximum
            target_min: Target range minimum
            target_max: Target range maximum

        Returns:
            Scaled value
        """
        if original_max <= original_min:
            return target_min

        scaled = (value - original_min) / (original_max - original_min)
        return target_min + scaled * (target_max - target_min)


class MetricsCalculator:
    """Calculates performance metrics."""

    @staticmethod
    def calculate_fraud_percentage(predictions: List[Dict]) -> float:
        """Calculate percentage of fraudulent transactions."""
        if not predictions:
            return 0.0

        fraud_count = sum(1 for p in predictions if p.get("is_fraud", False))
        return (fraud_count / len(predictions)) * 100

    @staticmethod
    def calculate_avg_confidence(predictions: List[Dict]) -> float:
        """Calculate average confidence score."""
        if not predictions:
            return 0.0

        confidences = [p.get("confidence", 0) for p in predictions]
        return np.mean(confidences)

    @staticmethod
    def get_high_risk_transactions(predictions: List[Dict], threshold: float = 0.8) -> List[Dict]:
        """
        Get transactions with high fraud probability.

        Args:
            predictions: List of prediction dictionaries
            threshold: Fraud probability threshold

        Returns:
            List of high-risk transactions
        """
        return [p for p in predictions if p.get("fraud_probability", 0) >= threshold]


class ReportGenerator:
    """Generates reports and summaries."""

    @staticmethod
    def generate_prediction_report(predictions: List[Dict]) -> Dict:
        """
        Generate comprehensive prediction report.

        Args:
            predictions: List of prediction dictionaries

        Returns:
            Report dictionary
        """
        if not predictions:
            return {
                "total_transactions": 0,
                "report_generated_at": datetime.now().isoformat(),
                "error": "No predictions provided",
            }

        frauds = [p for p in predictions if p.get("is_fraud", False)]

        report = {
            "total_transactions": len(predictions),
            "fraudulent_transactions": len(frauds),
            "legitimate_transactions": len(predictions) - len(frauds),
            "fraud_percentage": (len(frauds) / len(predictions)) * 100,
            "average_fraud_confidence": (
                np.mean([p["fraud_probability"] for p in frauds]) if frauds else 0
            ),
            "average_legitimate_confidence": (
                np.mean(
                    [
                        p["legitimate_probability"]
                        for p in predictions
                        if not p.get("is_fraud", False)
                    ]
                )
                if len(predictions) > len(frauds)
                else 0
            ),
            "high_confidence_frauds": sum(1 for p in frauds if p["confidence"] >= 0.9),
            "report_generated_at": datetime.now().isoformat(),
        }

        return report

    @staticmethod
    def format_prediction_summary(prediction: Dict) -> str:
        """
        Format a single prediction as a human-readable summary.

        Args:
            prediction: Prediction dictionary

        Returns:
            Formatted summary string
        """
        status = "FRAUDULENT" if prediction.get("is_fraud") else "LEGITIMATE"
        confidence = prediction.get("confidence", 0) * 100

        return (
            f"Status: {status} | "
            f"Confidence: {confidence:.2f}% | "
            f"Fraud Probability: {prediction.get('fraud_probability', 0)*100:.2f}%"
        )


def get_timestamp() -> str:
    """Get current timestamp as ISO format string."""
    return datetime.now().isoformat()


def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
    """Safely divide two numbers, returning default if denominator is zero."""
    return numerator / denominator if denominator != 0 else default
