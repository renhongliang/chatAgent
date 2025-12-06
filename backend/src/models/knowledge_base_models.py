"""Knowledge base data models"""

from datetime import datetime
from typing import Any, Dict, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class KnowledgeBase(BaseModel):
    """Knowledge base model"""

    id: UUID
    name: str = Field(..., max_length=100)
    description: Optional[str] = None
    status: str = Field(..., pattern="^(pending|processing|ready|error)$")
    file_path: Optional[str] = None
    file_type: Optional[str] = Field(None, pattern="^(pdf|txt|docx|md)$")
    vector_store_id: str
    created_at: datetime
    updated_at: datetime
    metadata: Optional[Dict[str, Any]] = None

    class Config:
        json_schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "name": "产品文档",
                "description": "产品使用手册",
                "status": "ready",
                "file_path": "/data/files/kb_123.pdf",
                "file_type": "pdf",
                "vector_store_id": "kb_123e4567-e89b-12d3-a456-426614174000",
                "created_at": "2025-01-27T10:00:00Z",
                "updated_at": "2025-01-27T10:00:00Z",
                "metadata": {"file_size": 1024000, "page_count": 50},
            }
        }


class KnowledgeBaseInfo(BaseModel):
    """Knowledge base info for list responses"""

    id: UUID
    name: str
    status: str
    created_at: datetime
    file_type: Optional[str] = None
    description: Optional[str] = None
    document_count: Optional[int] = None

    class Config:
        json_schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "name": "产品文档",
                "status": "ready",
                "created_at": "2025-01-27T10:00:00Z",
                "file_type": "pdf",
                "description": "产品使用手册",
                "document_count": 150,
            }
        }


class KnowledgeBaseCreateRequest(BaseModel):
    """Request model for creating knowledge base"""

    name: str = Field(..., max_length=100)
    description: Optional[str] = None


class KnowledgeBaseListResponse(BaseModel):
    """Response model for knowledge base list"""

    knowledge_bases: list[KnowledgeBaseInfo]
    total: int

