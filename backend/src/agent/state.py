"""LangGraph agent state schema"""

from typing import List, Optional, TypedDict
from uuid import UUID

from src.models.chat_models import VectorSearchResult


class AgentState(TypedDict):
    """Agent state schema for LangGraph workflow"""

    # Input
    question: str
    session_id: Optional[UUID]
    model_type: Optional[str]

    # Retrieval
    knowledge_base_ids: Optional[List[UUID]]
    search_results: Optional[List[VectorSearchResult]]
    context: Optional[str]

    # Chat history
    chat_history: Optional[List]

    # Generation
    response: Optional[str]
    message_id: Optional[UUID]

    # Error handling
    error: Optional[str]
    error_type: Optional[str]

