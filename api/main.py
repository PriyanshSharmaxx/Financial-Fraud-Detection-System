"""
FastAPI Application - Fraud Detection System
RESTful API for fraud detection predictions and model management.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routes import batch_router, health_router, model_router, predictions_router
from src.config import API_CONFIG, settings
from src.logger_config import setup_logger

# Initialize logger
logger = setup_logger("api")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load model artifacts on startup and log clean shutdown."""
    logger.info("Fraud Detection API starting up...")
    try:
        from src.model_loader import get_model_loader

        model_loader = get_model_loader()
        if model_loader.load_all():
            logger.info("Models loaded successfully")
        else:
            logger.warning("Failed to load models during startup")
    except Exception as exc:
        logger.error(f"Startup error: {exc}")

    yield
    logger.info("Fraud Detection API shutting down...")


# Create FastAPI app
app = FastAPI(
    title="Fraud Detection API",
    description="Enterprise-grade fraud detection REST API",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    lifespan=lifespan,
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.security["cors_origins"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health_router, prefix="/api/v1", tags=["Health"])
app.include_router(predictions_router, prefix="/api/v1", tags=["Predictions"])
app.include_router(batch_router, prefix="/api/v1", tags=["Batch"])
app.include_router(model_router, prefix="/api/v1", tags=["Model"])


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Welcome to Fraud Detection API",
        "version": "1.0.0",
        "docs": "/api/docs",
        "status": "operational",
    }


@app.get("/api/v1/status")
async def get_status():
    """Get API status."""
    return {
        "status": "operational",
        "version": "1.0.0",
        "timestamp": __import__("datetime").datetime.now().isoformat(),
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "api.main:app",
        host=API_CONFIG["host"],
        port=API_CONFIG["port"],
        reload=API_CONFIG["debug"],
        workers=API_CONFIG["workers"],
        log_level="info",
    )
