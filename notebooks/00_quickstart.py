"""
Quick Start Guide
Getting started with the Fraud Detection System
"""

# ============================================================================
# QUICK START GUIDE - Fraud Detection System
# ============================================================================

# 1. Installation
# ================
print("""
STEP 1: Installation
====================

1.1 Clone repository:
    git clone <repository-url>
    cd fraud-detection

1.2 Create virtual environment:
    python3 -m venv venv
    source venv/bin/activate  # On Windows: venv\\Scripts\\activate

1.3 Install dependencies:
    pip install -r requirements.txt

1.4 Copy environment configuration:
    cp .env.example .env
    # Edit .env if needed
""")

# 2. Verify Installation
# ======================
print("""
STEP 2: Verify Installation
============================

Check that all modules can be imported:
""")

try:
    import src
    import api
    import pandas as pd
    import numpy as np
    import streamlit
    import fastapi
    print("✅ All modules imported successfully!")
except ImportError as e:
    print(f"❌ Import error: {e}")

# 3. Load Models
# ==============
print("""
STEP 3: Load Models
===================

Load the pre-trained model and scaler:
""")

from src.model_loader import get_model_loader

model_loader = get_model_loader()
print("Loading models...")
if model_loader.load_all():
    print("✅ Models loaded successfully!")
    info = model_loader.get_model_info()
    print(f"   Model Type: {info['type']}")
    print(f"   Version: {info['version']}")
else:
    print("❌ Failed to load models")

# 4. Make a Prediction
# ====================
print("""
STEP 4: Make a Prediction
==========================

Make a single fraud prediction:
""")

from src.predictor import get_predictor

# Create sample features (30 PCA features)
sample_features = [0.0] * 30

predictor = get_predictor()
try:
    result = predictor.predict_single(sample_features)
    print(f"Prediction Result:")
    print(f"  Is Fraud: {result['is_fraud']}")
    print(f"  Confidence: {result['confidence']*100:.2f}%")
    print(f"  Fraud Probability: {result['fraud_probability']*100:.2f}%")
except Exception as e:
    print(f"❌ Prediction failed: {e}")

# 5. Run Dashboard
# ================
print("""
STEP 5: Run Dashboard
=====================

Start the Streamlit dashboard in a new terminal:
    python run_dashboard.py

Dashboard will be available at: http://localhost:8501
""")

# 6. Run API Server
# =================
print("""
STEP 6: Run API Server
======================

Start the FastAPI backend in another terminal:
    python run_api.py

API will be available at: http://localhost:8000
API Documentation: http://localhost:8000/api/docs
""")

# 7. Test API
# ===========
print("""
STEP 7: Test API
================

Use curl or Python requests to test the API:

curl -X POST http://localhost:8000/api/v1/predict \\
  -H "Content-Type: application/json" \\
  -d '{"features": [0.0, 1.5, -1.2, ...]}'

Or run: python notebooks/03_api_examples.py
""")

# 8. Run Tests
# ============
print("""
STEP 8: Run Tests
=================

Execute the test suite:
    python run_tests.py

This will run all unit and integration tests.
""")

# 9. Configuration
# ================
print("""
STEP 9: Configuration
=====================

Edit configuration in src/config.py:
  - Model paths
  - API host/port
  - Prediction thresholds
  - Logging settings

Or use environment variables (.env file)
""")

# 10. Next Steps
# ==============
print("""
STEP 10: Next Steps
===================

1. Explore the code:
   - Review src/config.py for settings
   - Check api/routes.py for endpoints
   - Look at dashboard/app.py for UI

2. Customize for your needs:
   - Update fraud_threshold
   - Modify dashboard UI
   - Add custom API endpoints

3. Deploy to production:
   - Use Docker (docker-compose up)
   - Deploy to AWS/GCP/Azure
   - Set up monitoring

4. Read documentation:
   - Full README.md
   - API documentation: /api/docs
   - Example notebooks

For more help:
- Check README.md
- Review issue tracker
- Read code comments
- Check CONTRIBUTING.md
""")

print("\n" + "=" * 70)
print("QUICK START GUIDE COMPLETE")
print("=" * 70)
