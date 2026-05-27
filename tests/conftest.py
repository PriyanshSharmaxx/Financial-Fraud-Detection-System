"""
Pytest Configuration and Fixtures
"""

import sys
from pathlib import Path

import pytest

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))


@pytest.fixture(scope="session")
def test_data():
    """Provide sample test data."""
    import numpy as np

    return {
        "features": [float(i) * 0.1 for i in range(30)],
        "features_array": np.random.randn(10, 30),
        "transaction_ids": [f"TXN_{i:03d}" for i in range(10)],
    }


@pytest.fixture(scope="session")
def model_loader():
    """Provide a model loader instance."""
    from src.model_loader import get_model_loader

    loader = get_model_loader()
    return loader


@pytest.fixture(scope="session")
def predictor():
    """Provide a predictor instance."""
    from src.predictor import get_predictor

    predictor = get_predictor()
    return predictor


@pytest.fixture
def api_client():
    """Provide FastAPI test client."""
    from fastapi.testclient import TestClient

    from api.main import app

    return TestClient(app)


@pytest.fixture
def sample_prediction_request():
    """Provide a sample prediction request."""
    return {"features": [0.0] * 30, "transaction_id": "TEST_001"}


@pytest.fixture
def sample_batch_request():
    """Provide a sample batch request."""
    return {
        "transactions": [
            {"features": [0.0] * 30, "transaction_id": f"TXN_{i:03d}"} for i in range(5)
        ]
    }


@pytest.fixture(autouse=True)
def reset_imports():
    """Reset imports between tests."""
    yield
    # Cleanup after test


# Pytest configuration
def pytest_configure(config):
    """Configure pytest."""
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line("markers", "integration: marks tests as integration tests")


# Pytest plugins
pytest_plugins = [
    "pytest_cov",
]
