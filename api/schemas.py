"""
API Schemas - Pydantic models for request/response validation
"""

from datetime import datetime
from typing import Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class PredictionRequest(BaseModel):
    """Single prediction request schema."""

    model_config = ConfigDict(
        json_schema_extra={"example": {"features": [0.0] * 30, "transaction_id": "TXN_001"}}
    )

    features: List[float] = Field(
        ..., min_length=30, max_length=30, description="List of 30 features for the transaction"
    )
    transaction_id: Optional[str] = Field(None, description="Optional transaction ID")

    @field_validator("features")
    @classmethod
    def validate_features(cls, v):
        """Validate features are numeric and not NaN."""
        for i, feature in enumerate(v):
            if not isinstance(feature, (int, float)):
                raise ValueError(f"Feature {i} must be numeric")
            if feature != feature:  # NaN check
                raise ValueError(f"Feature {i} is NaN")
        return v


class PredictionResponse(BaseModel):
    """Single prediction response schema."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "transaction_id": "TXN_001",
                "prediction": 0,
                "is_fraud": False,
                "fraud_probability": 0.05,
                "legitimate_probability": 0.95,
                "confidence": 0.95,
                "confidence_threshold_met": True,
                "timestamp": "2024-05-27T10:30:00",
            }
        }
    )

    transaction_id: Optional[str]
    prediction: int = Field(..., description="0=Legitimate, 1=Fraudulent")
    is_fraud: bool = Field(..., description="Whether transaction is fraudulent")
    fraud_probability: float = Field(..., ge=0, le=1, description="Probability of fraud")
    legitimate_probability: float = Field(..., ge=0, le=1, description="Probability of legitimate")
    confidence: float = Field(..., ge=0, le=1, description="Model confidence")
    confidence_threshold_met: bool = Field(..., description="Whether confidence threshold was met")
    timestamp: datetime = Field(default_factory=datetime.now)


class BatchPredictionRequest(BaseModel):
    """Batch prediction request schema."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "transactions": [
                    {"features": [0.0] * 30, "transaction_id": "TXN_001"},
                    {"features": [0.1] * 30, "transaction_id": "TXN_002"},
                ]
            }
        }
    )

    transactions: List[Dict] = Field(
        ..., description="List of transaction dictionaries with features"
    )


class BatchPredictionResponse(BaseModel):
    """Batch prediction response schema."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "total_transactions": 100,
                "fraudulent_count": 5,
                "legitimate_count": 95,
                "fraud_rate": 0.05,
                "avg_confidence": 0.92,
                "predictions": [],
                "timestamp": "2024-05-27T10:30:00",
            }
        }
    )

    total_transactions: int
    fraudulent_count: int
    legitimate_count: int
    fraud_rate: float = Field(..., ge=0, le=1)
    avg_confidence: float = Field(..., ge=0, le=1)
    predictions: List[PredictionResponse]
    timestamp: datetime = Field(default_factory=datetime.now)


class ModelInfoResponse(BaseModel):
    """Model information response schema."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "loaded": True,
                "version": "1.0.0",
                "model_type": "RandomForest",
                "model_loaded": True,
                "scaler_loaded": True,
                "features_count": 30,
                "timestamp": "2024-05-27T10:30:00",
            }
        }
    )

    loaded: bool
    version: str
    model_type: str
    model_loaded: bool
    scaler_loaded: bool
    features_count: int = 30
    timestamp: datetime = Field(default_factory=datetime.now)


class HealthResponse(BaseModel):
    """Health check response schema."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "status": "operational",
                "version": "1.0.0",
                "timestamp": "2024-05-27T10:30:00",
                "model_status": True,
            }
        }
    )

    status: str = Field(..., description="Service status (operational/degraded/down)")
    version: str
    timestamp: datetime = Field(default_factory=datetime.now)
    model_status: bool = Field(..., description="Whether model is loaded")


class ErrorResponse(BaseModel):
    """Error response schema."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "error": "ValidationError",
                "detail": "Invalid features provided",
                "timestamp": "2024-05-27T10:30:00",
            }
        }
    )

    error: str
    detail: str
    timestamp: datetime = Field(default_factory=datetime.now)
