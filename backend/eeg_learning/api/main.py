"""
Main FastAPI application module.
Provides the core API setup and configuration.
"""
import logging
from typing import Dict

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from eeg_learning.core.config import Settings, get_settings

from .routers import device, sessions, users

# Configure logging with proper format
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def create_application() -> FastAPI:
    """
    Create and configure the FastAPI application.

    Returns:
        FastAPI: Configured application instance
    """
    settings = get_settings()

    app = FastAPI(
        title="EEG Learning System API",
        description="API for EEG-based adaptive learning system",
        version="1.0.0",
        docs_url="/api/docs",
        openapi_url="/api/openapi.json",
    )

    # Configure CORS with proper settings
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Register API routers
    _register_routers(app)
    # Register exception handlers
    _register_exception_handlers(app)
    # Register health check
    _register_health_check(app)

    return app


def _register_routers(app: FastAPI) -> None:
    """Register API routers with proper prefixes."""
    app.include_router(device.router, prefix="/api/v1/device", tags=["device"])
    app.include_router(users.router, prefix="/api/v1/users", tags=["users"])
    app.include_router(sessions.router, prefix="/api/v1/sessions", tags=["sessions"])


def _register_exception_handlers(app: FastAPI) -> None:
    """Register custom exception handlers."""

    @app.exception_handler(Exception)
    async def general_exception_handler(request, exc: Exception):
        """Handle general exceptions."""
        logger.error(f"Unhandled exception: {exc}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={"error": exc.__class__.__name__, "message": str(exc)},
        )


def _register_health_check(app: FastAPI) -> None:
    """Register health check endpoint."""

    @app.get("/api/health")
    async def health_check(settings: Settings = Depends(get_settings)) -> Dict:
        """Health check endpoint."""
        return {
            "status": "healthy",
            "environment": settings.environment,
            "version": "1.0.0",
        }


# Create application instance
app = create_application()
