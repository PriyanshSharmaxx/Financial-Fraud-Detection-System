"""
Logger Configuration Module
Provides centralized logging setup for the entire application.
Supports both file and console logging with proper formatting.
"""

import logging
import logging.handlers
from pathlib import Path

from src.config import LOG_CONFIG


def setup_logger(name: str = "fraud_detection") -> logging.Logger:
    """
    Setup and configure application logger.

    Args:
        name: Logger name

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, LOG_CONFIG["log_level"]))

    # Create logs directory if it doesn't exist
    log_path = Path(LOG_CONFIG["log_file"])
    log_path.parent.mkdir(parents=True, exist_ok=True)

    # Formatter
    formatter = logging.Formatter(
        fmt="%(asctime)s - %(name)s - %(levelname)s - %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
    )

    # File handler with rotation
    file_handler = logging.handlers.RotatingFileHandler(
        filename=LOG_CONFIG["log_file"],
        maxBytes=LOG_CONFIG["max_bytes"],
        backupCount=LOG_CONFIG["backup_count"],
    )
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    return logger


# Global logger instance
logger = setup_logger()
