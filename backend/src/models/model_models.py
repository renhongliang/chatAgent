"""Model information data models"""

from typing import Optional

from pydantic import BaseModel


class ModelInfo(BaseModel):
    """Model information"""

    id: str
    name: str
    description: str
    available: bool
    config: Optional[dict] = None

    class Config:
        json_schema_extra = {
            "example": {
                "id": "deepseek",
                "name": "DeepSeek",
                "description": "DeepSeek AI model via API",
                "available": True,
                "config": {"base_url": "https://api.deepseek.com"},
            }
        }


class ModelListResponse(BaseModel):
    """Response model for model list"""

    models: list[ModelInfo]

