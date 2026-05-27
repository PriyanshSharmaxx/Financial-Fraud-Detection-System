"""
Model Loader Module
Handles loading, validation, and management of ML models and preprocessors.
Supports model versioning and operational readiness checks.
"""

import logging
import pickle
from pathlib import Path
from typing import Any, Optional

from src.config import MODEL_CONFIG

logger = logging.getLogger(__name__)


class ModelLoader:
    """
    Responsible for loading and managing ML models and scalers.
    Implements caching and error handling for production stability.
    """

    def __init__(self):
        """Initialize the model loader."""
        self.model = None
        self.scaler = None
        self.model_metadata = {
            "loaded": False,
            "version": MODEL_CONFIG.get("version", "unknown"),
            "type": MODEL_CONFIG.get("model_type", "unknown"),
        }

    def load_model(self, model_path: Optional[str] = None) -> Any:
        """
        Load the fraud detection model from disk.

        Args:
            model_path: Path to the model pickle file.
                       Uses config default if None.

        Returns:
            Loaded model object

        Raises:
            FileNotFoundError: If model file doesn't exist
            pickle.UnpicklingError: If model file is corrupted
        """
        try:
            path = Path(model_path or MODEL_CONFIG["model_path"])

            if not path.exists():
                raise FileNotFoundError(f"Model not found at {path}")

            with open(path, "rb") as f:
                self.model = pickle.load(f)

            logger.info(f"Model loaded successfully from {path}")
            self.model_metadata["loaded"] = True
            return self.model

        except FileNotFoundError as e:
            logger.error(f"Model file not found: {e}")
            raise
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise

    def load_scaler(self, scaler_path: Optional[str] = None) -> Any:
        """
        Load the feature scaler from disk.

        Args:
            scaler_path: Path to the scaler pickle file.
                        Uses config default if None.

        Returns:
            Loaded scaler object

        Raises:
            FileNotFoundError: If scaler file doesn't exist
            pickle.UnpicklingError: If scaler file is corrupted
        """
        try:
            path = Path(scaler_path or MODEL_CONFIG["scaler_path"])

            if not path.exists():
                raise FileNotFoundError(f"Scaler not found at {path}")

            with open(path, "rb") as f:
                self.scaler = pickle.load(f)

            logger.info(f"Scaler loaded successfully from {path}")
            return self.scaler

        except FileNotFoundError as e:
            logger.error(f"Scaler file not found: {e}")
            raise
        except Exception as e:
            logger.error(f"Error loading scaler: {e}")
            raise

    def load_all(self) -> bool:
        """
        Load both model and scaler.

        Returns:
            True if both loaded successfully, False otherwise
        """
        try:
            self.load_model()
            self.load_scaler()
            logger.info("All models loaded successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to load all models: {e}")
            return False

    def is_ready(self) -> bool:
        """
        Check if model and scaler are ready for inference.

        Returns:
            True if both model and scaler are loaded
        """
        return self.model is not None and self.scaler is not None

    def get_model_info(self) -> dict:
        """
        Get metadata about the loaded model.

        Returns:
            Dictionary containing model metadata
        """
        return {
            **self.model_metadata,
            "model_loaded": self.model is not None,
            "scaler_loaded": self.scaler is not None,
        }

    def validate_model(self) -> bool:
        """
        Validate that the model has required methods for inference.

        Returns:
            True if model is valid, False otherwise
        """
        if self.model is None:
            logger.warning("Model is not loaded")
            return False

        required_methods = ["predict", "predict_proba"]
        for method in required_methods:
            if not hasattr(self.model, method):
                logger.error(f"Model missing required method: {method}")
                return False

        logger.info("Model validation successful")
        return True


# Global model loader instance
_model_loader = None


def get_model_loader() -> ModelLoader:
    """
    Get or create the global model loader instance (singleton pattern).

    Returns:
        ModelLoader instance
    """
    global _model_loader
    if _model_loader is None:
        _model_loader = ModelLoader()
    return _model_loader
