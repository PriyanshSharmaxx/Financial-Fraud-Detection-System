"""
Fraud Predictor Module
Handles fraud predictions and probability calculations.
Implements feature scaling, input validation, and confidence thresholds.
"""

import logging
from typing import Dict, List

import numpy as np
import pandas as pd

from src.config import settings
from src.model_loader import get_model_loader

logger = logging.getLogger(__name__)


class FraudPredictor:
    """
    Fraud detection predictor class.
    Handles model predictions with proper scaling and confidence metrics.
    """

    def __init__(self):
        """Initialize the predictor with model loader."""
        self.model_loader = get_model_loader()
        self.fraud_threshold = settings.prediction["fraud_threshold"]
        self.confidence_threshold = settings.prediction["confidence_threshold"]

    def predict_single(self, features: List[float]) -> Dict:
        """
        Predict fraud for a single transaction.

        Args:
            features: List of 30 feature values (excluding Class)

        Returns:
            Dictionary with prediction and confidence

        Raises:
            ValueError: If features are invalid or model not loaded
        """
        if not self.model_loader.is_ready():
            raise ValueError("Model or scaler not loaded. Call load_model first.")

        try:
            # Convert to numpy array and validate
            features_array = np.array(features).reshape(1, -1)

            if features_array.shape[1] != 30:
                raise ValueError(f"Expected 30 features, got {features_array.shape[1]}")

            # Scale features
            scaled_features = self.model_loader.scaler.transform(features_array)

            # Make prediction
            prediction = self.model_loader.model.predict(scaled_features)[0]
            probability = self.model_loader.model.predict_proba(scaled_features)[0]

            # Extract fraud probability
            fraud_prob = probability[1]  # Probability of fraud (class 1)
            legit_prob = probability[0]  # Probability of legitimate (class 0)

            result = {
                "prediction": int(prediction),
                "is_fraud": prediction == 1,
                "fraud_probability": float(fraud_prob),
                "legitimate_probability": float(legit_prob),
                "confidence": float(max(fraud_prob, legit_prob)),
                "confidence_threshold_met": max(fraud_prob, legit_prob)
                >= self.confidence_threshold,
            }

            logger.debug(f"Prediction for single transaction: {result}")
            return result

        except Exception as e:
            logger.error(f"Error in single prediction: {e}")
            raise

    def predict_batch(self, features_df: pd.DataFrame) -> List[Dict]:
        """
        Predict fraud for multiple transactions.

        Args:
            features_df: DataFrame with 30 feature columns

        Returns:
            List of prediction dictionaries

        Raises:
            ValueError: If features are invalid or model not loaded
        """
        if not self.model_loader.is_ready():
            raise ValueError("Model or scaler not loaded. Call load_model first.")

        try:
            if features_df.shape[1] != 30:
                raise ValueError(f"Expected 30 features, got {features_df.shape[1]}")

            # Scale features
            scaled_features = self.model_loader.scaler.transform(features_df.values)

            # Make predictions
            predictions = self.model_loader.model.predict(scaled_features)
            probabilities = self.model_loader.model.predict_proba(scaled_features)

            results = []
            for i, (pred, probs) in enumerate(zip(predictions, probabilities)):
                fraud_prob = probs[1]
                legit_prob = probs[0]

                result = {
                    "index": i,
                    "prediction": int(pred),
                    "is_fraud": pred == 1,
                    "fraud_probability": float(fraud_prob),
                    "legitimate_probability": float(legit_prob),
                    "confidence": float(max(fraud_prob, legit_prob)),
                    "confidence_threshold_met": max(fraud_prob, legit_prob)
                    >= self.confidence_threshold,
                }
                results.append(result)

            logger.info(f"Batch prediction completed for {len(results)} transactions")
            return results

        except Exception as e:
            logger.error(f"Error in batch prediction: {e}")
            raise

    def get_fraud_distribution(self, predictions: List[Dict]) -> Dict:
        """
        Calculate fraud statistics from predictions.

        Args:
            predictions: List of prediction dictionaries

        Returns:
            Dictionary with fraud statistics
        """
        total = len(predictions)
        frauds = sum(1 for p in predictions if p["is_fraud"])
        legitimate = total - frauds

        return {
            "total_transactions": total,
            "fraudulent_count": frauds,
            "legitimate_count": legitimate,
            "fraud_rate": frauds / total if total > 0 else 0,
            "legitimate_rate": legitimate / total if total > 0 else 0,
        }

    def get_confidence_distribution(self, predictions: List[Dict]) -> Dict:
        """
        Get confidence level distribution.

        Args:
            predictions: List of prediction dictionaries

        Returns:
            Dictionary with confidence metrics
        """
        if not predictions:
            return {"mean": 0, "min": 0, "max": 0, "std": 0}

        confidences = [p["confidence"] for p in predictions]
        confidences_array = np.array(confidences)

        return {
            "mean_confidence": float(confidences_array.mean()),
            "min_confidence": float(confidences_array.min()),
            "max_confidence": float(confidences_array.max()),
            "std_confidence": float(confidences_array.std()),
        }


# Global predictor instance
_predictor = None


def get_predictor() -> FraudPredictor:
    """
    Get or create the global predictor instance (singleton pattern).

    Returns:
        FraudPredictor instance
    """
    global _predictor
    if _predictor is None:
        _predictor = FraudPredictor()
    return _predictor
