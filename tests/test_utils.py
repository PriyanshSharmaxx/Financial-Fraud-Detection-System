"""
Unit Tests for Fraud Detection System
Tests for core modules, utilities, and functionality.
"""

import unittest

import numpy as np
import pandas as pd

from src.config import settings
from src.utils import DataValidator, FeatureProcessor, MetricsCalculator, ReportGenerator


class TestDataValidator(unittest.TestCase):
    """Test data validation utilities."""

    def test_validate_features_valid(self):
        """Test validation of valid features."""
        features = [0.0] * 30
        self.assertTrue(DataValidator.validate_features(features))

    def test_validate_features_invalid_count(self):
        """Test validation with wrong feature count."""
        features = [0.0] * 29
        self.assertFalse(DataValidator.validate_features(features))

    def test_validate_features_with_nan(self):
        """Test validation with NaN values."""
        features = [0.0] * 29 + [np.nan]
        self.assertFalse(DataValidator.validate_features(features))

    def test_validate_features_with_inf(self):
        """Test validation with Inf values."""
        features = [0.0] * 29 + [np.inf]
        self.assertFalse(DataValidator.validate_features(features))

    def test_validate_dataframe_valid(self):
        """Test validation of valid DataFrame."""
        df = pd.DataFrame(np.random.rand(10, 30))
        columns = list(df.columns)
        self.assertTrue(DataValidator.validate_dataframe(df, columns))

    def test_validate_dataframe_missing_columns(self):
        """Test validation with missing columns."""
        df = pd.DataFrame(np.random.rand(10, 10))
        required = [f"col_{i}" for i in range(15)]
        self.assertFalse(DataValidator.validate_dataframe(df, required))


class TestFeatureProcessor(unittest.TestCase):
    """Test feature processing utilities."""

    def test_normalize_amount(self):
        """Test amount normalization."""
        normalized = FeatureProcessor.normalize_amount(12500, 0, 25000)
        self.assertAlmostEqual(normalized, 0.5)

    def test_normalize_amount_clipping(self):
        """Test amount normalization with clipping."""
        normalized = FeatureProcessor.normalize_amount(30000, 0, 25000)
        self.assertEqual(normalized, 1.0)

    def test_normalize_time(self):
        """Test time normalization."""
        normalized = FeatureProcessor.normalize_time(43200, 86400)  # 12 hours
        self.assertAlmostEqual(normalized, 0.5)

    def test_scale_to_range(self):
        """Test scaling to different range."""
        scaled = FeatureProcessor.scale_to_range(50, 0, 100, 0, 1)
        self.assertAlmostEqual(scaled, 0.5)


class TestMetricsCalculator(unittest.TestCase):
    """Test metrics calculation utilities."""

    def setUp(self):
        """Set up test data."""
        self.predictions = [
            {"is_fraud": True, "confidence": 0.9},
            {"is_fraud": False, "confidence": 0.8},
            {"is_fraud": False, "confidence": 0.85},
        ]

    def test_calculate_fraud_percentage(self):
        """Test fraud percentage calculation."""
        percentage = MetricsCalculator.calculate_fraud_percentage(self.predictions)
        self.assertAlmostEqual(percentage, 33.33, places=1)

    def test_calculate_avg_confidence(self):
        """Test average confidence calculation."""
        avg = MetricsCalculator.calculate_avg_confidence(self.predictions)
        expected = (0.9 + 0.8 + 0.85) / 3
        self.assertAlmostEqual(avg, expected)

    def test_get_high_risk_transactions(self):
        """Test high-risk transaction filtering."""
        self.predictions.append({"is_fraud": True, "fraud_probability": 0.95})
        high_risk = MetricsCalculator.get_high_risk_transactions(self.predictions, threshold=0.9)
        self.assertEqual(len(high_risk), 1)


class TestReportGenerator(unittest.TestCase):
    """Test report generation utilities."""

    def setUp(self):
        """Set up test data."""
        self.predictions = [
            {
                "is_fraud": True,
                "confidence": 0.95,
                "fraud_probability": 0.92,
                "legitimate_probability": 0.08,
            },
            {
                "is_fraud": False,
                "confidence": 0.88,
                "fraud_probability": 0.15,
                "legitimate_probability": 0.85,
            },
        ]

    def test_generate_prediction_report(self):
        """Test prediction report generation."""
        report = ReportGenerator.generate_prediction_report(self.predictions)

        self.assertEqual(report["total_transactions"], 2)
        self.assertEqual(report["fraudulent_transactions"], 1)
        self.assertEqual(report["legitimate_transactions"], 1)
        self.assertAlmostEqual(report["fraud_percentage"], 50.0)

    def test_format_prediction_summary(self):
        """Test prediction summary formatting."""
        pred = self.predictions[0]
        summary = ReportGenerator.format_prediction_summary(pred)

        self.assertIn("FRAUDULENT", summary)
        self.assertIn("95.00%", summary)


class TestConfiguration(unittest.TestCase):
    """Test configuration settings."""

    def test_model_config_exists(self):
        """Test model configuration."""
        self.assertIsNotNone(settings.model)
        self.assertIn("model_type", settings.model)

    def test_api_config_exists(self):
        """Test API configuration."""
        self.assertIsNotNone(settings.api)
        self.assertIn("host", settings.api)
        self.assertIn("port", settings.api)

    def test_data_config_features(self):
        """Test data configuration."""
        self.assertEqual(len(settings.data["feature_columns"]), 30)
        self.assertIn("Time", settings.data["feature_columns"])
        self.assertIn("Amount", settings.data["feature_columns"])


if __name__ == "__main__":
    unittest.main()
