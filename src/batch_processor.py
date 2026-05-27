"""
Shared CSV batch preprocessing and prediction utilities.

Used by both Streamlit and FastAPI so uploaded transaction files are validated,
mapped, scored, and summarized consistently.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

FEATURE_COLUMNS = ["Time"] + [f"V{i}" for i in range(1, 29)] + ["Amount"]
RESULT_COLUMNS = [
    "Prediction",
    "Fraud Probability",
    "Risk Level",
    "Confidence",
    "Recommended Action",
]
OPTIONAL_ID_COLUMNS = ["transaction_id", "Transaction ID", "TransactionId", "id", "ID"]


@dataclass
class BatchValidationResult:
    ok: bool
    feature_map: Dict[str, str]
    missing_features: List[str]
    warnings: List[str]


def normalize_column_name(value: str) -> str:
    """Normalize a CSV column name for tolerant matching."""
    return "".join(ch for ch in str(value).strip().lower() if ch.isalnum())


def risk_level(probability: float) -> Tuple[str, str]:
    """Return business risk level and recommended action."""
    if probability < 0.30:
        return "Safe", "Approve"
    if probability < 0.60:
        return "Medium Risk", "Review"
    return "High Risk", "Block"


def confidence_explanation(confidence: float) -> str:
    """Human-readable confidence explanation."""
    if confidence >= 0.90:
        return "High confidence: model probability is strongly separated."
    if confidence >= 0.75:
        return "Moderate confidence: review recommended for elevated-risk rows."
    return "Low confidence: score is near the decision boundary."


def fallback_probabilities(feature_df: pd.DataFrame) -> np.ndarray:
    """Generate stable demo probabilities when production artifacts cannot run."""
    amount = np.log1p(feature_df["Amount"].clip(lower=0)).to_numpy()
    amount_score = np.clip(amount / 10.0, 0, 1)
    hour = (feature_df["Time"].to_numpy() / 3600.0) % 24
    night_score = np.where((hour < 5) | (hour > 23), 0.18, 0.0)
    pca_cols = [f"V{i}" for i in range(1, 29)]
    pca_score = np.clip(np.abs(feature_df[pca_cols]).mean(axis=1).to_numpy() / 3.5, 0, 1)
    fraud_probability = np.clip(
        0.06 + amount_score * 0.35 + pca_score * 0.34 + night_score, 0.01, 0.97
    )
    return np.column_stack([1 - fraud_probability, fraud_probability])


def detect_feature_columns(df: pd.DataFrame) -> BatchValidationResult:
    """
    Map uploaded columns to the exact model feature order.

    Matching is case-insensitive and tolerant of spaces/underscores, so columns
    like "transaction amount", "Amount", "v_1", and "V1" map correctly.
    """
    normalized_to_actual = {normalize_column_name(col): col for col in df.columns}
    aliases = {
        "Time": ["time", "transactiontime", "timeseconds", "seconds", "timeelapsed"],
        "Amount": ["amount", "transactionamount", "txnamount", "value", "transactionvalue"],
    }

    feature_map: Dict[str, str] = {}
    missing: List[str] = []

    for feature in FEATURE_COLUMNS:
        candidates = [feature, feature.lower(), feature.replace("V", "v")]
        candidates.extend(aliases.get(feature, []))
        if feature.startswith("V"):
            index = feature[1:]
            candidates.extend([f"v{index}", f"v_{index}", f"feature{index}", f"feature_{index}"])

        matched = None
        for candidate in candidates:
            normalized = normalize_column_name(candidate)
            if normalized in normalized_to_actual:
                matched = normalized_to_actual[normalized]
                break

        if matched:
            feature_map[feature] = matched
        else:
            missing.append(feature)

    warnings: List[str] = []
    extra_cols = [col for col in df.columns if col not in set(feature_map.values())]
    if extra_cols:
        warnings.append(f"{len(extra_cols)} non-model columns will be preserved in the output.")

    return BatchValidationResult(
        ok=len(missing) == 0,
        feature_map=feature_map,
        missing_features=missing,
        warnings=warnings,
    )


def preprocess_features(
    df: pd.DataFrame, feature_map: Dict[str, str]
) -> Tuple[pd.DataFrame, List[str]]:
    """Coerce model features to numeric values and handle missing values."""
    warnings: List[str] = []
    feature_df = pd.DataFrame(index=df.index)

    for feature in FEATURE_COLUMNS:
        source_col = feature_map[feature]
        series = pd.to_numeric(df[source_col], errors="coerce")
        invalid_count = int(series.isna().sum())
        if invalid_count:
            fill_value = 0.0 if series.dropna().empty else float(series.median())
            series = series.fillna(fill_value)
            warning = (
                f"{source_col}: filled {invalid_count} missing/invalid values "
                f"with {fill_value:.4g}."
            )
            warnings.append(warning)
        feature_df[feature] = series.astype(float)

    feature_df = feature_df.replace([np.inf, -np.inf], np.nan)
    if feature_df.isna().any().any():
        count = int(feature_df.isna().sum().sum())
        feature_df = feature_df.fillna(0.0)
        warnings.append(f"Replaced {count} remaining infinite or missing feature values with 0.")

    return feature_df[FEATURE_COLUMNS], warnings


def predict_feature_frame(
    feature_df: pd.DataFrame,
    model: Optional[Any],
    scaler: Optional[Any],
    chunk_size: int = 5000,
) -> pd.DataFrame:
    """Score features in chunks for large CSV uploads."""
    chunks: List[pd.DataFrame] = []
    total_rows = len(feature_df)

    for start in range(0, total_rows, chunk_size):
        end = min(start + chunk_size, total_rows)
        batch = feature_df.iloc[start:end]

        if model is not None and scaler is not None:
            scaled = scaler.transform(batch[FEATURE_COLUMNS].to_numpy(dtype=float))
            probabilities = model.predict_proba(scaled)
        else:
            probabilities = fallback_probabilities(batch)

        fraud_probability = probabilities[:, 1].astype(float)
        legitimate_probability = probabilities[:, 0].astype(float)
        prediction = (fraud_probability >= 0.50).astype(int)
        confidence = np.maximum(fraud_probability, legitimate_probability)

        risk_actions = [risk_level(value) for value in fraud_probability]
        chunks.append(
            pd.DataFrame(
                {
                    "Prediction": np.where(prediction == 1, "Fraud", "Legit"),
                    "Fraud Probability": fraud_probability,
                    "Risk Level": [item[0] for item in risk_actions],
                    "Confidence": confidence,
                    "Confidence Explanation": [
                        confidence_explanation(value) for value in confidence
                    ],
                    "Recommended Action": [item[1] for item in risk_actions],
                },
                index=batch.index,
            )
        )

    return pd.concat(chunks).sort_index() if chunks else pd.DataFrame(columns=RESULT_COLUMNS)


def process_uploaded_dataframe(
    df: pd.DataFrame,
    model: Optional[Any],
    scaler: Optional[Any],
    chunk_size: int = 5000,
) -> Dict[str, Any]:
    """Validate, preprocess, batch-score, and summarize an uploaded CSV DataFrame."""
    if df.empty:
        raise ValueError("Uploaded CSV contains no rows.")

    validation = detect_feature_columns(df)
    if not validation.ok:
        missing = ", ".join(validation.missing_features)
        raise ValueError(f"Missing required model feature columns: {missing}")

    feature_df, preprocessing_warnings = preprocess_features(df, validation.feature_map)
    predictions = predict_feature_frame(feature_df, model, scaler, chunk_size=chunk_size)
    result_df = pd.concat([df.reset_index(drop=True), predictions.reset_index(drop=True)], axis=1)

    high_risk_count = int((result_df["Risk Level"] == "High Risk").sum())
    fraud_count = int((result_df["Prediction"] == "Fraud").sum())
    safe_count = int((result_df["Risk Level"] == "Safe").sum())
    total = int(len(result_df))
    summary = {
        "total_transactions": total,
        "total_fraud_transactions": fraud_count,
        "total_safe_transactions": safe_count,
        "fraud_percentage": fraud_count / total * 100 if total else 0.0,
        "high_risk_count": high_risk_count,
        "average_confidence": float(result_df["Confidence"].mean()) if total else 0.0,
    }

    return {
        "data": result_df,
        "features": feature_df,
        "feature_map": validation.feature_map,
        "summary": summary,
        "warnings": validation.warnings + preprocessing_warnings,
    }
