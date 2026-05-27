"""
API Usage Examples
Demonstrates how to use the fraud detection API
"""

import requests
import json
import pandas as pd
from typing import List, Dict

# API Configuration
API_BASE_URL = "http://localhost:8000/api/v1"
HEADERS = {"Content-Type": "application/json"}

print("=" * 70)
print("FRAUD DETECTION API - USAGE EXAMPLES")
print("=" * 70)

# ============================================================================
# Example 1: Health Check
# ============================================================================

print("\n1. Health Check")
print("-" * 70)

response = requests.get(f"{API_BASE_URL}/health", headers=HEADERS)
print(f"Status Code: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")

# ============================================================================
# Example 2: Single Prediction
# ============================================================================

print("\n2. Single Transaction Prediction")
print("-" * 70)

# Create sample transaction with 30 features
sample_features = [0.0] * 30  # Replace with actual feature values
prediction_data = {
    "features": sample_features,
    "transaction_id": "TXN_001"
}

response = requests.post(
    f"{API_BASE_URL}/predict",
    json=prediction_data,
    headers=HEADERS
)

print(f"Status Code: {response.status_code}")
result = response.json()
print(f"Response: {json.dumps(result, indent=2)}")

if result.get("is_fraud"):
    print("⚠️  ALERT: Fraudulent transaction detected!")
else:
    print("✅ Transaction appears legitimate")

# ============================================================================
# Example 3: Batch Prediction
# ============================================================================

print("\n3. Batch Prediction")
print("-" * 70)

batch_data = {
    "transactions": [
        {"features": [0.0] * 30, "transaction_id": f"TXN_{i:03d}"}
        for i in range(5)
    ]
}

response = requests.post(
    f"{API_BASE_URL}/predict-batch",
    json=batch_data,
    headers=HEADERS
)

print(f"Status Code: {response.status_code}")
batch_result = response.json()
print(f"Total Transactions: {batch_result['total_transactions']}")
print(f"Fraudulent: {batch_result['fraudulent_count']}")
print(f"Fraud Rate: {batch_result['fraud_rate']*100:.2f}%")
print(f"Average Confidence: {batch_result['avg_confidence']*100:.2f}%")

# ============================================================================
# Example 4: CSV Upload
# ============================================================================

print("\n4. CSV File Upload for Batch Prediction")
print("-" * 70)

# Create sample CSV
sample_csv = "data/sample.csv"
features_df = pd.DataFrame(
    np.random.randn(10, 30),
    columns=[f"V{i}" for i in range(1, 29)] + ["Time", "Amount"]
)
features_df.to_csv(sample_csv, index=False)

with open(sample_csv, 'rb') as f:
    files = {'file': (sample_csv, f)}
    response = requests.post(
        f"{API_BASE_URL}/predict-csv",
        files=files
    )

print(f"Status Code: {response.status_code}")
csv_result = response.json()
print(f"Transactions processed: {csv_result.get('total_transactions', 'N/A')}")

# ============================================================================
# Example 5: Model Information
# ============================================================================

print("\n5. Model Information")
print("-" * 70)

response = requests.get(f"{API_BASE_URL}/model/info", headers=HEADERS)
print(f"Status Code: {response.status_code}")
model_info = response.json()
print(f"Response: {json.dumps(model_info, indent=2)}")

# ============================================================================
# Example 6: Model Validation
# ============================================================================

print("\n6. Model Validation")
print("-" * 70)

response = requests.get(f"{API_BASE_URL}/model/validation", headers=HEADERS)
print(f"Status Code: {response.status_code}")
validation_result = response.json()
print(f"Model Valid: {validation_result['valid']}")
print(f"Model Loaded: {validation_result['model_loaded']}")
print(f"Scaler Loaded: {validation_result['scaler_loaded']}")

# ============================================================================
# Example 7: Error Handling
# ============================================================================

print("\n7. Error Handling - Invalid Input")
print("-" * 70)

invalid_data = {
    "features": [0.0] * 29  # Wrong number of features
}

response = requests.post(
    f"{API_BASE_URL}/predict",
    json=invalid_data,
    headers=HEADERS
)

print(f"Status Code: {response.status_code}")
if response.status_code != 200:
    print(f"Error: {response.json()['detail']}")

# ============================================================================
# Summary
# ============================================================================

print("\n" + "=" * 70)
print("API EXAMPLES COMPLETED")
print("=" * 70)
print("\nAvailable Endpoints:")
print("  GET  /health              - Check API health")
print("  POST /predict             - Single prediction")
print("  POST /predict-proba       - Probability distribution")
print("  POST /predict-batch       - Batch predictions")
print("  POST /predict-csv         - CSV file upload")
print("  GET  /model/info          - Model information")
print("  GET  /model/validation    - Validate model")
print("  POST /model/reload        - Reload model")
print("  GET  /metrics             - API metrics")
print("\nDocumentation: http://localhost:8000/api/docs")
