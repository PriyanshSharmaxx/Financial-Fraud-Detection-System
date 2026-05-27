"""
Integration Tests for Fraud Detection System
Tests for end-to-end workflows and API functionality.
"""

import unittest

from fastapi.testclient import TestClient

from api.main import app
from api.schemas import PredictionRequest


class TestAPIEndpoints(unittest.TestCase):
    """Test FastAPI endpoints."""

    def setUp(self):
        """Set up test client."""
        self.client = TestClient(app)

    def test_health_check(self):
        """Test health check endpoint."""
        response = self.client.get("/api/v1/health")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("status", data)
        self.assertIn("model_status", data)

    def test_root_endpoint(self):
        """Test root endpoint."""
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("message", data)
        self.assertIn("version", data)

    def test_status_endpoint(self):
        """Test status endpoint."""
        response = self.client.get("/api/v1/status")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "operational")

    def test_model_info_endpoint(self):
        """Test model info endpoint."""
        response = self.client.get("/api/v1/model/info")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("version", data)
        self.assertIn("model_type", data)

    def test_predict_endpoint_invalid_features(self):
        """Test prediction with invalid features."""
        response = self.client.post("/api/v1/predict", json={"features": [0.0] * 29})  # Wrong count
        self.assertEqual(response.status_code, 422)

    def test_metrics_endpoint(self):
        """Test metrics endpoint."""
        response = self.client.get("/api/v1/metrics")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("api_version", data)


class TestDataValidation(unittest.TestCase):
    """Test data validation in API."""

    def test_prediction_request_validation(self):
        """Test PredictionRequest validation."""
        valid_features = [float(i) for i in range(30)]
        request = PredictionRequest(features=valid_features)
        self.assertEqual(len(request.features), 30)

    def test_prediction_request_wrong_count(self):
        """Test PredictionRequest with wrong feature count."""
        with self.assertRaises(ValueError):
            PredictionRequest(features=[0.0] * 29)


class TestDocumentation(unittest.TestCase):
    """Test API documentation endpoints."""

    def setUp(self):
        """Set up test client."""
        self.client = TestClient(app)

    def test_openapi_schema(self):
        """Test OpenAPI schema generation."""
        response = self.client.get("/openapi.json")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("openapi", data)
        self.assertIn("paths", data)

    def test_swagger_docs(self):
        """Test Swagger UI."""
        response = self.client.get("/api/docs")
        self.assertEqual(response.status_code, 200)


if __name__ == "__main__":
    unittest.main()
