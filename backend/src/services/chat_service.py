"""Chat service orchestrating agent workflow"""

import logging
from typing import List, Optional
from uuid import UUID, uuid4

from langchain_core.messages import HumanMessage, AIMessage

from src.agent.state import AgentState
from src.agent.workflow import agent_workflow
from src.lib.errors import ModelError
from src.models.chat_models import ChatRequest, ChatResponse, VectorSearchResult

logger = logging.getLogger(__name__)


class ChatService:
    """Service for handling chat interactions"""

    def __init__(self):
        """Initialize chat service"""
        self.workflow = agent_workflow

    def _convert_history_to_messages(
        self, history: Optional[List]
    ) -> List:
        """
        Convert chat history to LangChain message format

        Args:
            history: List of chat messages (dict or ChatMessage objects) with role and content

        Returns:
            List of LangChain messages
        """
        if not history:
            return []

        messages = []
        for msg in history:
            # Handle both dict and ChatMessage Pydantic model
            if isinstance(msg, dict):
                role = msg.get("role", "")
                content = msg.get("content", "")
            else:
                # Pydantic model
                role = msg.role
                content = msg.content
            
            if role == "user":
                messages.append(HumanMessage(content=content))
            elif role == "assistant":
                messages.append(AIMessage(content=content))

        return messages

    async def process_chat(
        self, request: ChatRequest, knowledge_base_ids: Optional[List[UUID]] = None
    ) -> ChatResponse:
        """
        Process chat request and return response

        Args:
            request: Chat request
            knowledge_base_ids: List of active knowledge base IDs to query

        Returns:
            ChatResponse with agent reply
        """
        try:
            # Convert history to LangChain messages
            chat_history = self._convert_history_to_messages(request.history)

            # Initialize agent state
            initial_state: AgentState = {
                "question": request.message,
                "session_id": request.session_id or uuid4(),
                "model_type": request.model or "deepseek",
                "knowledge_base_ids": knowledge_base_ids,
                "search_results": None,
                "context": None,
                "chat_history": chat_history,
                "response": None,
                "message_id": None,
                "error": None,
                "error_type": None,
            }

            # Execute workflow
            logger.info(f"Processing chat request for session: {initial_state['session_id']}")
            final_state = await self.workflow.ainvoke(initial_state)

            # Check for errors
            if final_state.get("error") and not final_state.get("response"):
                raise ModelError(final_state["error"])

            # Build response
            response = ChatResponse(
                session_id=final_state["session_id"] or initial_state["session_id"],
                message_id=final_state["message_id"] or uuid4(),
                content=final_state.get("response", "抱歉，无法生成回复。"),
                sources=final_state.get("search_results"),
            )

            logger.info(f"Chat response generated successfully for session: {response.session_id}")
            return response

        except Exception as e:
            logger.error(f"Error processing chat: {e}")
            raise

    async def process_chat_stream(
        self, request: ChatRequest, knowledge_base_ids: Optional[List[UUID]] = None
    ):
        """
        Process chat request and yield streaming response chunks

        Args:
            request: Chat request
            knowledge_base_ids: List of active knowledge base IDs to query

        Yields:
            ChatStreamChunk objects
        """
        try:
            # Convert history to LangChain messages
            chat_history = self._convert_history_to_messages(request.history)

            # Initialize agent state
            initial_state: AgentState = {
                "question": request.message,
                "session_id": request.session_id or uuid4(),
                "model_type": request.model or "deepseek",
                "knowledge_base_ids": knowledge_base_ids,
                "search_results": None,
                "context": None,
                "chat_history": chat_history,
                "response": None,
                "message_id": None,
                "error": None,
                "error_type": None,
            }

            # Execute workflow (for now, use ainvoke and stream the result)
            # TODO: Implement true streaming using LLM's streaming capability
            logger.info(f"Processing streaming chat request for session: {initial_state['session_id']}")
            final_state = await self.workflow.ainvoke(initial_state)

            # Check for errors
            if final_state.get("error") and not final_state.get("response"):
                error_msg = final_state.get("error", "未知错误")
                yield {
                    "chunk": f"错误: {error_msg}",
                    "done": True,
                    "message_id": str(uuid4()),
                    "session_id": str(initial_state["session_id"]),
                }
                return

            message_id = final_state.get("message_id") or uuid4()
            session_id = final_state.get("session_id") or initial_state["session_id"]
            response_text = final_state.get("response", "抱歉，无法生成回复。")

            # Stream response in chunks
            chunk_size = 10  # Characters per chunk
            for i in range(0, len(response_text), chunk_size):
                chunk = response_text[i : i + chunk_size]
                yield {
                    "chunk": chunk,
                    "done": i + chunk_size >= len(response_text),
                    "message_id": str(message_id),
                    "session_id": str(session_id),
                }

        except Exception as e:
            logger.error(f"Error processing streaming chat: {e}", exc_info=True)
            yield {
                "chunk": f"错误: {str(e)}",
                "done": True,
                "message_id": str(uuid4()),
                "session_id": str(request.session_id or uuid4()),
            }


# Global chat service instance
chat_service = ChatService()

