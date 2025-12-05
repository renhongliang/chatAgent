"""Model API routes"""

import logging

from fastapi import APIRouter, HTTPException

from src.lib.errors import BaseAppError
from src.lib.model_factory import model_factory
from src.models.model_models import ModelInfo, ModelListResponse

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/models", response_model=ModelListResponse)
async def list_models():
    """List all available models"""
    try:
        models_data = model_factory.get_available_models()
        models = [
            ModelInfo(
                id=model["id"],
                name=model["name"],
                description=model["description"],
                available=model["available"],
            )
            for model in models_data
        ]
        return ModelListResponse(models=models)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(
            status_code=500,
            detail={
                "error": "INTERNAL_ERROR",
                "message": "获取模型列表时发生内部错误",
                "retryable": True,
            },
        )

