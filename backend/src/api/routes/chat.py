"""Chat API routes"""

import logging
from uuid import UUID

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from sse_starlette.sse import EventSourceResponse

from src.lib.errors import BaseAppError, ModelError
from src.models.chat_models import ChatRequest, ChatResponse, ChatStreamChunk
from src.services.chat_service import chat_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Non-streaming chat endpoint"""
    try:
        # Use knowledge base IDs from request, or None to query all
        active_kb_ids = request.knowledge_base_ids

        response = await chat_service.process_chat(request, knowledge_base_ids=active_kb_ids)
        return response

    except ModelError as e:
        logger.error(f"Model error: {e}")
        raise HTTPException(status_code=503, detail=str(e))
    except BaseAppError as e:
        logger.error(f"Application error: {e}")
        raise HTTPException(
            status_code=500,
            detail={
                "error": e.error_code,
                "message": e.message,
                "retryable": e.retryable,
            },
        )
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(
            status_code=500,
            detail={
                "error": "INTERNAL_ERROR",
                "message": "处理请求时发生内部错误",
                "retryable": True,
            },
        )


@router.post("/chat/stream")
async def chat_stream(request: ChatRequest):
    """Streaming chat endpoint using Server-Sent Events"""
    try:
        # Use knowledge base IDs from request, or None to query all
        active_kb_ids = request.knowledge_base_ids

        async def generate():
            """Generate SSE events"""
            try:
                async for chunk_data in chat_service.process_chat_stream(
                    request, knowledge_base_ids=active_kb_ids
                ):
                    chunk = ChatStreamChunk(**chunk_data)
                    # Format as SSE - EventSourceResponse expects dict with 'event' and 'data' keys
                    yield {
                        "event": "chunk",
                        "data": chunk.model_dump_json(),
                    }
                    
                    # If done, send final event
                    if chunk.done:
                        yield {
                            "event": "done",
                            "data": chunk.model_dump_json(),
                        }
            except Exception as e:
                logger.error(f"Error in stream generation: {e}", exc_info=True)
                error_chunk = ChatStreamChunk(
                    chunk=f"错误: {str(e)}",
                    done=True,
                    message_id=UUID("00000000-0000-0000-0000-000000000000"),
                    session_id=request.session_id or UUID("00000000-0000-0000-0000-000000000000"),
                )
                yield {
                    "event": "error",
                    "data": error_chunk.model_dump_json(),
                }

        return EventSourceResponse(generate())

    except Exception as e:
        logger.error(f"Error in streaming endpoint: {e}")
        raise HTTPException(
            status_code=500,
            detail={
                "error": "STREAM_ERROR",
                "message": "流式响应时发生错误",
                "retryable": True,
            },
        )

