"""Chat-related Pydantic models"""

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field

from src.models.base import BaseEntity


class ChatMessage(BaseModel):
    """Chat message in history"""

    role: str = Field(..., description="Message role: 'user' or 'assistant'")
    content: str = Field(..., description="Message content")


class ChatRequest(BaseModel):
    """Chat request model"""

    message: str = Field(..., max_length=10000, description="User message content")
    session_id: Optional[UUID] = Field(default=None, description="Session ID (optional for new sessions)")
    streaming: bool = Field(default=False, description="Whether to use streaming response")
    model: Optional[str] = Field(
        default=None, description="Override user's model selection"
    )
    knowledge_base_ids: Optional[List[UUID]] = Field(
        default=None, description="List of active knowledge base IDs to query"
    )
    history: Optional[List[ChatMessage]] = Field(
        default=None, description="Chat history messages for context"
    )


class VectorSearchResult(BaseModel):
    """Vector search result model"""

    content: str = Field(..., description="Matched text content")
    score: float = Field(..., description="Similarity score")
    metadata: dict = Field(default_factory=dict, description="Metadata (source KB, position, etc.)")
    knowledge_base_id: UUID = Field(..., description="Source knowledge base ID")


class ChatResponse(BaseModel):
    """Chat response model (non-streaming)"""

    session_id: UUID = Field(..., description="Session ID")
    message_id: UUID = Field(..., description="Message ID")
    content: str = Field(..., description="Agent reply content")
    sources: Optional[List[VectorSearchResult]] = Field(
        default=None, description="Referenced knowledge base sources"
    )
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Response timestamp")


class ChatStreamChunk(BaseModel):
    """Chat streaming response chunk"""

    chunk: str = Field(..., description="Text chunk content")
    done: bool = Field(default=False, description="Whether streaming is complete")
    message_id: UUID = Field(..., description="Message ID")
    session_id: UUID = Field(..., description="Session ID")

