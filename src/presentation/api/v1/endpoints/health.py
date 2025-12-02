"""Health check endpoint."""

from fastapi import APIRouter
from datetime import datetime

from src.config import settings

router = APIRouter(tags=["Health"])


@router.get("/health")
async def health_check():
    """
    Health check endpoint.
    
    Returns service status and basic information.
    """
    return {
        "status": "healthy",
        "service": settings.app_name,
        "version": settings.app_version,
        "environment": settings.environment,
        "timestamp": datetime.utcnow().isoformat()
    }


@router.get("/health/detailed")
async def detailed_health_check():
    """
    Detailed health check with service configuration.
    """
    return {
        "status": "healthy",
        "service": settings.app_name,
        "version": settings.app_version,
        "environment": settings.environment,
        "configuration": {
            "ocr_enabled": True,
            "ai_enabled": bool(settings.gemini_api_key),
            "storage_enabled": True,
            "max_file_size_mb": settings.max_file_size_mb,
            "allowed_extensions": settings.allowed_extensions,
        },
        "timestamp": datetime.utcnow().isoformat()
    }
