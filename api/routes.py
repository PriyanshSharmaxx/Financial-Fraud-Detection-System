"""
API Routes - FastAPI route handlers
"""

import io
from datetime import datetime
from typing import Dict

import pandas as pd
from fastapi import APIRouter, File, HTTPException, Query, UploadFile

from api.schemas import (
    BatchPredictionRequest,
    BatchPredictionResponse,
    HealthResponse,
    ModelInfoResponse,
    PredictionRequest,
    PredictionResponse,
)
from src.batch_processor import process_uploaded_dataframe
from src.logger_config import setup_logger
from src.model_loader import get_model_loader
from src.predictor import get_predictor
from src.utils import DataValidator

logger = setup_logger("api")

# Create routers
health_router = APIRouter()
predictions_router = APIRouter()
batch_router = APIRouter()
model_router = APIRouter()


# ============================================================================
# Health Check Routes
# ============================================================================


@health_router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Check API and model health status.

    Returns:
        HealthResponse: Health status information
    """
    try:
        model_loader = get_model_loader()
        model_status = model_loader.is_ready()

        return HealthResponse(
            status="operational" if model_status else "degraded",
            version="1.0.0",
            model_status=model_status,
        )
    except Exception as e:
        logger.error(f"Health check error: {e}")
        raise HTTPException(status_code=503, detail="Service unavailable")


@health_router.get("/ready")
async def readiness_check():
    """
    Check if API is ready to accept requests.

    Returns:
        JSON indicating readiness
    """
    model_loader = get_model_loader()
    is_ready = model_loader.is_ready()

    if not is_ready:
        raise HTTPException(status_code=503, detail="Model not ready")

    return {"status": "ready", "ready": True}


# ============================================================================
# Single Prediction Routes
# ============================================================================


@predictions_router.post("/predict", response_model=PredictionResponse)
async def predict_single(request: PredictionRequest) -> PredictionResponse:
    """
    Make a fraud prediction for a single transaction.

    Args:
        request: PredictionRequest with features

    Returns:
        PredictionResponse with prediction and confidence

    Raises:
        HTTPException: If prediction fails
    """
    try:
        # Validate input
        if not DataValidator.validate_features(request.features):
            raise ValueError("Invalid features provided")

        # Get predictor
        predictor = get_predictor()
        if not predictor.model_loader.is_ready():
            raise ValueError("Model not loaded")

        # Make prediction
        result = predictor.predict_single(request.features)

        # Return response
        return PredictionResponse(
            transaction_id=request.transaction_id,
            prediction=result["prediction"],
            is_fraud=result["is_fraud"],
            fraud_probability=result["fraud_probability"],
            legitimate_probability=result["legitimate_probability"],
            confidence=result["confidence"],
            confidence_threshold_met=result["confidence_threshold_met"],
        )

    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail="Prediction failed")


@predictions_router.post("/predict-proba")
async def predict_probability(request: PredictionRequest) -> Dict:
    """
    Get probability distribution for a transaction.

    Args:
        request: PredictionRequest with features

    Returns:
        Dictionary with probability distribution
    """
    try:
        predictor = get_predictor()
        result = predictor.predict_single(request.features)

        return {
            "fraud_probability": result["fraud_probability"],
            "legitimate_probability": result["legitimate_probability"],
            "timestamp": datetime.now().isoformat(),
        }
    except Exception as e:
        logger.error(f"Probability prediction error: {e}")
        raise HTTPException(status_code=500, detail="Failed to get probabilities")


# ============================================================================
# Batch Prediction Routes
# ============================================================================


@batch_router.post("/predict-batch", response_model=BatchPredictionResponse)
async def predict_batch(request: BatchPredictionRequest) -> BatchPredictionResponse:
    """
    Make fraud predictions for multiple transactions.

    Args:
        request: BatchPredictionRequest with list of transactions

    Returns:
        BatchPredictionResponse with all predictions and statistics

    Raises:
        HTTPException: If batch prediction fails
    """
    try:
        if not request.transactions:
            raise ValueError("No transactions provided")

        predictor = get_predictor()

        # Convert transactions to DataFrame
        features_list = [t.get("features") for t in request.transactions]
        features_df = pd.DataFrame(features_list)

        # Validate
        if not DataValidator.validate_dataframe(features_df, features_df.columns.tolist()):
            raise ValueError("Invalid transaction data")

        # Make predictions
        predictions = predictor.predict_batch(features_df)

        # Generate statistics
        fraud_count = sum(1 for p in predictions if p["is_fraud"])
        total = len(predictions)

        # Build response
        prediction_responses = [
            PredictionResponse(
                transaction_id=(
                    request.transactions[i].get("transaction_id")
                    if i < len(request.transactions)
                    else None
                ),
                **p,
            )
            for i, p in enumerate(predictions)
        ]

        return BatchPredictionResponse(
            total_transactions=total,
            fraudulent_count=fraud_count,
            legitimate_count=total - fraud_count,
            fraud_rate=fraud_count / total if total > 0 else 0,
            avg_confidence=sum(p["confidence"] for p in predictions) / total if total > 0 else 0,
            predictions=prediction_responses,
        )

    except ValueError as e:
        logger.error(f"Batch validation error: {e}")
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error(f"Batch prediction error: {e}")
        raise HTTPException(status_code=500, detail="Batch prediction failed")


@batch_router.post("/predict-csv")
async def predict_from_csv(
    file: UploadFile = File(...),
    include_rows: bool = Query(False, description="Return all predicted rows as JSON records"),
    sample_size: int = Query(
        25, ge=1, le=500, description="Number of predicted rows to include in sample"
    ),
    chunk_size: int = Query(5000, ge=100, le=50000, description="Rows scored per batch chunk"),
) -> Dict:
    """
    Make predictions from uploaded CSV file.

    Args:
        file: CSV file with transaction features

    Returns:
        Dictionary with predictions and statistics
    """
    try:
        if not file.filename or not file.filename.lower().endswith(".csv"):
            raise HTTPException(
                status_code=400, detail="Invalid file type. Please upload a CSV file."
            )

        contents = await file.read()
        if not contents:
            raise HTTPException(status_code=400, detail="Uploaded CSV is empty.")

        try:
            df = pd.read_csv(io.BytesIO(contents))
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Invalid CSV file: {exc}")

        model_loader = get_model_loader()
        processed = process_uploaded_dataframe(
            df=df,
            model=model_loader.model,
            scaler=model_loader.scaler,
            chunk_size=chunk_size,
        )
        result_df = processed["data"]

        response = {
            "filename": file.filename,
            "model_status": "loaded" if model_loader.is_ready() else "demo",
            "summary": processed["summary"],
            "feature_map": processed["feature_map"],
            "warnings": processed["warnings"],
            "predictions_sample": result_df.head(sample_size).to_dict(orient="records"),
            "fraud_only_sample": result_df[result_df["Prediction"] == "Fraud"]
            .head(sample_size)
            .to_dict(orient="records"),
            "timestamp": datetime.now().isoformat(),
        }
        if include_rows:
            response["predicted_rows"] = result_df.to_dict(orient="records")

        return response

    except HTTPException:
        raise
    except ValueError as e:
        logger.error(f"CSV validation error: {e}")
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error(f"CSV prediction error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to process CSV: {e}")


# ============================================================================
# Model Information Routes
# ============================================================================


@model_router.get("/model/info", response_model=ModelInfoResponse)
async def get_model_info() -> ModelInfoResponse:
    """
    Get information about the loaded model.

    Returns:
        ModelInfoResponse with model metadata
    """
    try:
        model_loader = get_model_loader()
        info = model_loader.get_model_info()

        return ModelInfoResponse(
            loaded=info.get("loaded", False),
            version=info.get("version", "unknown"),
            model_type=info.get("type", "unknown"),
            model_loaded=info.get("model_loaded", False),
            scaler_loaded=info.get("scaler_loaded", False),
        )
    except Exception as e:
        logger.error(f"Error getting model info: {e}")
        raise HTTPException(status_code=500, detail="Failed to get model info")


@model_router.post("/model/reload")
async def reload_model() -> Dict:
    """
    Reload the model and scaler.

    Returns:
        JSON indicating reload status
    """
    try:
        model_loader = get_model_loader()
        success = model_loader.load_all()

        if not success:
            raise Exception("Failed to load models")

        logger.info("Model reloaded successfully")
        return {"status": "success", "message": "Model reloaded"}
    except Exception as e:
        logger.error(f"Model reload error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to reload model: {e}")


@model_router.get("/model/validation")
async def validate_model() -> Dict:
    """
    Validate the loaded model.

    Returns:
        JSON with validation results
    """
    try:
        model_loader = get_model_loader()
        is_valid = model_loader.validate_model()

        return {
            "valid": is_valid,
            "model_loaded": model_loader.model is not None,
            "scaler_loaded": model_loader.scaler is not None,
        }
    except Exception as e:
        logger.error(f"Model validation error: {e}")
        raise HTTPException(status_code=500, detail="Failed to validate model")


# ============================================================================
# Error Handlers
# ============================================================================


@predictions_router.get("/metrics")
async def get_metrics() -> Dict:
    """
    Get API metrics and statistics.

    Returns:
        Dictionary with metrics
    """
    return {
        "api_version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "service": "Fraud Detection API",
        "status": "operational",
    }
