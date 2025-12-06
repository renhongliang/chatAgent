"""Knowledge base API routes"""

import logging
from pathlib import Path
from uuid import UUID

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import JSONResponse

from src.lib.errors import BaseAppError, KnowledgeBaseError
from src.models.knowledge_base_models import (
    KnowledgeBase,
    KnowledgeBaseInfo,
    KnowledgeBaseListResponse,
)
from src.services.document_processor import document_processor
from src.services.knowledge_base_service import knowledge_base_service
from src.lib.file_storage import file_storage

logger = logging.getLogger(__name__)

router = APIRouter()

# Allowed file types
ALLOWED_EXTENSIONS = {".pdf", ".txt", ".docx", ".md"}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB


def validate_file(file: UploadFile) -> tuple[str | None, str | None]:
    """
    Validate uploaded file

    Returns:
        tuple: (file_type, error_message)
    """
    if not file.filename:
        return None, "文件名不能为空"

    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in ALLOWED_EXTENSIONS:
        return None, f"不支持的文件类型。支持的类型: {', '.join(ALLOWED_EXTENSIONS)}"

    file_type = file_ext[1:]  # Remove the dot
    return file_type, None


@router.post("/knowledge-bases", response_model=dict)
async def create_knowledge_base(name: str = Form(None)):
    """Create a new empty knowledge base"""
    """Create a new empty knowledge base"""
    try:
        kb_id = knowledge_base_service.create_knowledge_base(
            name=name or "新知识库"
        )
        return {
            "id": str(kb_id),
            "name": name or "新知识库",
            "status": "ready",
        }
    except KnowledgeBaseError as e:
        logger.error(f"Knowledge base error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(
            status_code=500,
            detail={
                "error": "INTERNAL_ERROR",
                "message": "创建知识库时发生内部错误",
                "retryable": True,
            },
        )


@router.post("/knowledge-bases/{kb_id}/documents", response_model=dict)
async def add_document_to_knowledge_base(kb_id: UUID, file: UploadFile = File(...)):
    """Add a document to an existing knowledge base"""
    try:
        # Validate that knowledge base exists
        kb = knowledge_base_service.get_knowledge_base(kb_id)
        if not kb:
            raise HTTPException(status_code=404, detail="知识库不存在")

        # Validate file
        file_type, error = validate_file(file)
        if error:
            raise HTTPException(status_code=400, detail=error)

        # Read file content
        content = await file.read()
        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400, detail=f"文件大小超过限制 ({MAX_FILE_SIZE / 1024 / 1024}MB)"
            )

        # Update status to processing
        knowledge_base_service.update_knowledge_base_status(kb_id, "processing")

        try:
            # Save file
            file_path = file_storage.save_file(
                content, file.filename or "upload", kb_id
            )

            # Process file and add to existing knowledge base
            result = document_processor.process_file(
                file_path=file_path,
                knowledge_base_id=kb_id,
                file_type=file_type,
            )

            # Update status to ready
            knowledge_base_service.update_knowledge_base_status(
                kb_id, "ready", file_path
            )

            return {
                "id": str(kb_id),
                "name": kb.name,
                "status": "ready",
                "document_count": result.get("document_count", 0),
                "chunk_count": result.get("chunk_count", 0),
            }

        except Exception as e:
            logger.error(f"Error processing file: {e}")
            # Update status to error
            knowledge_base_service.update_knowledge_base_status(kb_id, "error")
            raise HTTPException(
                status_code=500,
                detail=f"处理文件时发生错误: {str(e)}",
            )

    except HTTPException:
        raise
    except KnowledgeBaseError as e:
        logger.error(f"Knowledge base error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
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
                "message": "添加文档时发生内部错误",
                "retryable": True,
            },
        )


@router.get("/knowledge-bases", response_model=KnowledgeBaseListResponse)
async def list_knowledge_bases():
    """List all knowledge bases"""
    try:
        kb_list = knowledge_base_service.list_knowledge_bases()
        return KnowledgeBaseListResponse(
            knowledge_bases=kb_list, total=len(kb_list)
        )
    except KnowledgeBaseError as e:
        logger.error(f"Knowledge base error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(
            status_code=500,
            detail={
                "error": "INTERNAL_ERROR",
                "message": "获取知识库列表时发生内部错误",
                "retryable": True,
            },
        )


@router.get("/knowledge-bases/{kb_id}", response_model=KnowledgeBase)
async def get_knowledge_base(kb_id: UUID):
    """Get knowledge base details"""
    try:
        kb = knowledge_base_service.get_knowledge_base(kb_id)
        if not kb:
            raise HTTPException(status_code=404, detail="知识库不存在")
        return kb
    except HTTPException:
        raise
    except KnowledgeBaseError as e:
        logger.error(f"Knowledge base error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(
            status_code=500,
            detail={
                "error": "INTERNAL_ERROR",
                "message": "获取知识库详情时发生内部错误",
                "retryable": True,
            },
        )


@router.delete("/knowledge-bases/{kb_id}")
async def delete_knowledge_base(kb_id: UUID):
    """Delete a knowledge base"""
    try:
        knowledge_base_service.delete_knowledge_base(kb_id)
        return JSONResponse(
            status_code=200, content={"message": "知识库已删除", "id": str(kb_id)}
        )
    except KnowledgeBaseError as e:
        logger.error(f"Knowledge base error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(
            status_code=500,
            detail={
                "error": "INTERNAL_ERROR",
                "message": "删除知识库时发生内部错误",
                "retryable": True,
            },
        )

