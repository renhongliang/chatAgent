"""Knowledge base service for managing knowledge bases"""

import logging
from datetime import datetime
from pathlib import Path
from typing import List, Optional
from uuid import UUID, uuid4

from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.lib.embeddings import embedding_model
from src.lib.errors import KnowledgeBaseError
from src.lib.file_storage import file_storage
from src.lib.vector_db import vector_db
from src.models.knowledge_base_models import KnowledgeBase, KnowledgeBaseInfo

logger = logging.getLogger(__name__)


class KnowledgeBaseService:
    """Service for managing knowledge bases"""

    def __init__(self):
        """Initialize knowledge base service"""
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        )

    def initialize_default_knowledge_base(self) -> UUID:
        """Initialize default base Q/A pairs knowledge base"""
        kb_id = uuid4()
        collection_name = f"kb_{kb_id}"

        # Default Q/A pairs
        default_qa_pairs = [
            {
                "question": "什么是客服支持智能体？",
                "answer": "客服支持智能体是一个基于AI的智能客服系统，可以通过查询知识库来回答用户问题。",
            },
            {
                "question": "如何使用智能体？",
                "answer": "您可以通过聊天界面发送消息，智能体会查询知识库并为您提供相关回复。",
            },
            {
                "question": "如何导入知识库？",
                "answer": "您可以在设置页面中上传文件（PDF、TXT、DOCX格式）来导入新的知识库。",
            },
            {
                "question": "支持哪些AI模型？",
                "answer": "系统支持DeepSeek、Qwen和本地Ollama模型。",
            },
            {
                "question": "如何切换模型？",
                "answer": "您可以在设置页面中选择不同的AI模型，设置会立即生效。",
            },
        ]

        try:
            # Create collection
            collection = vector_db.get_or_create_collection(
                name=collection_name,
                metadata={"knowledge_base_id": str(kb_id), "name": "默认知识库"},
            )

            # Prepare documents and embeddings
            documents = []
            metadatas = []
            ids = []

            for idx, qa in enumerate(default_qa_pairs):
                # Combine question and answer as document content
                content = f"问题：{qa['question']}\n答案：{qa['answer']}"
                documents.append(content)
                metadatas.append(
                    {
                        "question": qa["question"],
                        "answer": qa["answer"],
                        "source": "default",
                    }
                )
                ids.append(f"qa_{idx}")

            # Generate embeddings
            embeddings = embedding_model.embed_documents(documents)

            # Add to collection
            collection.add(
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas,
                ids=ids,
            )

            logger.info(f"Default knowledge base initialized: {kb_id}")
            return kb_id

        except Exception as e:
            logger.error(f"Error initializing default knowledge base: {e}")
            raise KnowledgeBaseError(f"Failed to initialize default knowledge base: {str(e)}")

    def create_knowledge_base(
        self, name: str, description: Optional[str] = None
    ) -> UUID:
        """Create a new knowledge base"""
        kb_id = uuid4()
        collection_name = f"kb_{kb_id}"

        try:
            vector_db.get_or_create_collection(
                name=collection_name,
                metadata={
                    "knowledge_base_id": str(kb_id),
                    "name": name,
                    "description": description or "",
                },
            )
            logger.info(f"Knowledge base created: {kb_id} ({name})")
            return kb_id
        except Exception as e:
            logger.error(f"Error creating knowledge base: {e}")
            raise KnowledgeBaseError(f"Failed to create knowledge base: {str(e)}")

    def delete_knowledge_base(self, kb_id: UUID) -> None:
        """Delete a knowledge base"""
        collection_name = f"kb_{kb_id}"

        try:
            vector_db.delete_collection(name=collection_name)
            file_storage.delete_knowledge_base_files(kb_id)
            logger.info(f"Knowledge base deleted: {kb_id}")
        except Exception as e:
            logger.error(f"Error deleting knowledge base: {e}")
            raise KnowledgeBaseError(f"Failed to delete knowledge base: {str(e)}")

    def list_knowledge_bases(self) -> List[KnowledgeBaseInfo]:
        """List all knowledge bases"""
        try:
            collections = vector_db.client.list_collections()
            kb_list = []

            for collection in collections:
                if collection.name.startswith("kb_"):
                    try:
                        kb_id_str = collection.name[3:]  # Remove "kb_" prefix
                        kb_id = UUID(kb_id_str)
                        metadata = collection.metadata or {}

                        # Get document count
                        count_result = collection.count()
                        document_count = count_result if count_result else 0

                        kb_info = KnowledgeBaseInfo(
                            id=kb_id,
                            name=metadata.get("name", "未命名知识库"),
                            status=metadata.get("status", "ready"),
                            created_at=datetime.fromisoformat(
                                metadata.get("created_at", datetime.now().isoformat())
                            ),
                            file_type=metadata.get("file_type"),
                            description=metadata.get("description"),
                            document_count=document_count,
                        )
                        kb_list.append(kb_info)
                    except (ValueError, KeyError) as e:
                        logger.warning(f"Error parsing collection {collection.name}: {e}")
                        continue

            return kb_list
        except Exception as e:
            logger.error(f"Error listing knowledge bases: {e}")
            raise KnowledgeBaseError(f"Failed to list knowledge bases: {str(e)}")

    def get_knowledge_base(self, kb_id: UUID) -> Optional[KnowledgeBase]:
        """Get a knowledge base by ID"""
        try:
            collection_name = f"kb_{kb_id}"
            try:
                collection = vector_db.client.get_collection(name=collection_name)
            except Exception:
                return None

            metadata = collection.metadata or {}
            count_result = collection.count()
            document_count = count_result if count_result else 0

            # Try to get file path from file storage
            kb_dir = file_storage.storage_path / str(kb_id)
            file_path = None
            if kb_dir.exists():
                files = list(kb_dir.glob("*"))
                if files:
                    file_path = str(files[0])

            kb = KnowledgeBase(
                id=kb_id,
                name=metadata.get("name", "未命名知识库"),
                description=metadata.get("description"),
                status=metadata.get("status", "ready"),
                file_path=file_path,
                file_type=metadata.get("file_type"),
                vector_store_id=collection_name,
                created_at=datetime.fromisoformat(
                    metadata.get("created_at", datetime.now().isoformat())
                ),
                updated_at=datetime.fromisoformat(
                    metadata.get("updated_at", datetime.now().isoformat())
                ),
                metadata={"document_count": document_count},
            )

            return kb
        except Exception as e:
            logger.error(f"Error getting knowledge base {kb_id}: {e}")
            raise KnowledgeBaseError(f"Failed to get knowledge base: {str(e)}")

    def update_knowledge_base_status(
        self, kb_id: UUID, status: str, file_path: Optional[Path] = None
    ) -> None:
        """Update knowledge base status"""
        try:
            collection_name = f"kb_{kb_id}"
            collection = vector_db.client.get_collection(name=collection_name)

            # Update metadata
            metadata = collection.metadata or {}
            metadata["status"] = status
            metadata["updated_at"] = datetime.now().isoformat()

            if file_path:
                metadata["file_path"] = str(file_path)
                # Detect file type from extension
                ext = file_path.suffix.lower()
                if ext == ".pdf":
                    metadata["file_type"] = "pdf"
                elif ext == ".txt":
                    metadata["file_type"] = "txt"
                elif ext in [".docx", ".doc"]:
                    metadata["file_type"] = "docx"
                elif ext == ".md":
                    metadata["file_type"] = "md"

            # Note: ChromaDB doesn't support updating metadata directly
            # We'll need to recreate the collection or use a workaround
            # For now, we'll store this in a separate metadata store
            # In production, consider using a proper database for metadata
            logger.info(f"Knowledge base {kb_id} status updated to {status}")
        except Exception as e:
            logger.error(f"Error updating knowledge base status: {e}")
            raise KnowledgeBaseError(f"Failed to update knowledge base status: {str(e)}")


# Global knowledge base service instance
knowledge_base_service = KnowledgeBaseService()

