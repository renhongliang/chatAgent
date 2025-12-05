"""Vector search tool for RAG retrieval from ChromaDB"""

import logging
from typing import List, Optional
from uuid import UUID

from langchain_core.tools import BaseTool

from src.lib.embeddings import embedding_model
from src.lib.errors import VectorSearchError
from src.lib.vector_db import vector_db
from src.models.chat_models import VectorSearchResult

logger = logging.getLogger(__name__)


class VectorSearchTool(BaseTool):
    """Tool for searching knowledge bases using vector similarity"""

    name: str = "vector_search"
    description: str = "Search knowledge bases using vector similarity to find relevant information"

    def __init__(self, knowledge_base_ids: Optional[List[UUID]] = None, top_k: int = 5, **kwargs):
        """Initialize vector search tool"""
        super().__init__(**kwargs)
        # Use object.__setattr__ to bypass Pydantic's field validation
        # BaseTool is a Pydantic model, so we can't directly set attributes
        object.__setattr__(self, 'knowledge_base_ids', knowledge_base_ids or [])
        object.__setattr__(self, 'top_k', top_k)

    def _run(self, query: str) -> List[VectorSearchResult]:
        """Execute vector search"""
        try:
            # Generate query embedding
            query_embedding = embedding_model.embed_query(query)

            all_results: List[VectorSearchResult] = []

            # Search across all specified knowledge bases
            kb_ids_to_search = (
                self.knowledge_base_ids
                if self.knowledge_base_ids
                else self._get_all_knowledge_bases()
            )

            for kb_id in kb_ids_to_search:
                collection_name = f"kb_{kb_id}"
                try:
                    collection = vector_db.client.get_collection(name=collection_name)
                    # Query collection
                    results = collection.query(
                        query_embeddings=[query_embedding],
                        n_results=self.top_k,
                    )

                    # Convert to VectorSearchResult objects
                    if results["documents"] and len(results["documents"][0]) > 0:
                        for idx, doc in enumerate(results["documents"][0]):
                            result = VectorSearchResult(
                                content=doc,
                                score=results["distances"][0][idx]
                                if results["distances"]
                                else 0.0,
                                metadata=results["metadatas"][0][idx]
                                if results["metadatas"]
                                else {},
                                knowledge_base_id=kb_id,
                            )
                            all_results.append(result)
                except Exception as e:
                    logger.warning(f"Error querying knowledge base {kb_id}: {e}")
                    continue

            # Sort by score (descending) and return top_k
            all_results.sort(key=lambda x: x.score, reverse=True)
            return all_results[: self.top_k]

        except Exception as e:
            logger.error(f"Error in vector search: {e}")
            raise VectorSearchError(f"Vector search failed: {str(e)}")

    def _get_all_knowledge_bases(self) -> List[UUID]:
        """Get all knowledge base IDs from collections"""
        try:
            collections = vector_db.list_collections()
            kb_ids = []
            for col_name in collections:
                if col_name.startswith("kb_"):
                    try:
                        kb_id = UUID(col_name[3:])  # Remove "kb_" prefix
                        kb_ids.append(kb_id)
                    except ValueError:
                        continue
            return kb_ids
        except Exception as e:
            logger.error(f"Error getting knowledge bases: {e}")
            return []

