"""
Model Training & Evaluation Script
Train and evaluate the fraud detection model
"""

import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    classification_report, confusion_matrix, roc_auc_score,
    precision_recall_curve, f1_score
)
import pickle

# Load data
data_path = Path("data/creditcard.csv")
df = pd.read_csv(data_path)

# Prepare features and target
X = df.drop('Class', axis=1)
y = df['Class']

print("Dataset shape:", X.shape)
print("Class distribution:")
print(y.value_counts())

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print(f"\nTraining set: {X_train.shape}")
print(f"Test set: {X_test.shape}")

# Scale features
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# Train model
print("\nTraining Random Forest...")
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42,
    n_jobs=-1,
    class_weight='balanced'
)
model.fit(X_train_scaled, y_train)
print("✅ Model trained")

# Evaluate
y_pred = model.predict(X_test_scaled)
y_pred_proba = model.predict_proba(X_test_scaled)

print("\n" + "="*50)
print("MODEL EVALUATION")
print("="*50)

print("\nClassification Report:")
print(classification_report(y_test, y_pred))

print("\nConfusion Matrix:")
cm = confusion_matrix(y_test, y_pred)
print(cm)

print(f"\nROC-AUC Score: {roc_auc_score(y_test, y_pred_proba[:, 1]):.4f}")
print(f"F1-Score: {f1_score(y_test, y_pred):.4f}")

# Feature importance
feature_importance = pd.DataFrame({
    'Feature': X.columns,
    'Importance': model.feature_importances_
}).sort_values('Importance', ascending=False)

print("\nTop 10 Important Features:")
print(feature_importance.head(10))

# Save model
model_path = Path("models/fraud_model.pkl")
scaler_path = Path("models/scaler.pkl")

model_path.parent.mkdir(exist_ok=True)

with open(model_path, 'wb') as f:
    pickle.dump(model, f)

with open(scaler_path, 'wb') as f:
    pickle.dump(scaler, f)

print("\n✅ Model and scaler saved to models/")
print(f"   Model: {model_path}")
print(f"   Scaler: {scaler_path}")
