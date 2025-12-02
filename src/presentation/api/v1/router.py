"""API v1 router - combines all endpoint routers."""

from fastapi import APIRouter

from src.presentation.api.v1.endpoints import health, ocr, ai, processing

# Create main API router
api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(health.router)
api_router.include_router(ocr.router)
api_router.include_router(ai.router)
api_router.include_router(processing.router)
