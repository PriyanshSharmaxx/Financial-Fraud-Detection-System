# Architecture

## Overview

The system is organized around three layers:

- `dashboard/`: Streamlit analyst interface for real-time scoring, CSV upload, and fraud analytics.
- `api/`: FastAPI service exposing prediction, batch prediction, health, and model metadata endpoints.
- `src/`: shared application logic for configuration, model loading, prediction, validation, batch CSV processing, and logging.

## Runtime Flow

1. `src.model_loader.ModelLoader` loads `fraud_model.pkl` and `scaler.pkl`.
2. API requests or dashboard actions collect 30 model features in this order:
   `Time`, `V1` through `V28`, `Amount`.
3. `src.predictor.FraudPredictor` or `src.batch_processor` scales features and calls `predict_proba`.
4. Responses include fraud probability, legitimate probability, confidence, and risk level.
5. Streamlit renders KPIs, interactive Plotly charts, risk indicators, and exportable prediction tables.

## Batch CSV Processing

`src.batch_processor` provides shared CSV upload behavior for Streamlit and FastAPI:

- tolerant column mapping
- missing value handling
- chunked prediction for large files
- risk level classification
- confidence explanations
- summary metrics and export-ready prediction columns

## Deployment Shape

Recommended production deployment:

- Streamlit dashboard behind SSO or VPN
- FastAPI behind an API gateway
- model artifacts stored in an artifact registry or object storage
- structured logs shipped to a centralized logging platform
- uploaded CSV size limits enforced at the gateway
- secrets configured through environment variables or a secret manager
