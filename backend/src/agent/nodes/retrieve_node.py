"""Knowledge base retrieval node"""

import logging
from typing import List

from src.agent.state import AgentState
from src.lib.errors import VectorSearchError
from src.tools.vector_search_tool import VectorSearchTool

logger = logging.getLogger(__name__)


def retrieve_node(state: AgentState) -> AgentState:
    """Retrieve relevant information from knowledge bases"""
    question = state["question"]
    kb_ids = state.get("knowledge_base_ids")

    logger.info(f"Retrieving information for question: {question[:50]}...")

    try:
        # Create vector search tool
        search_tool = VectorSearchTool(knowledge_base_ids=kb_ids, top_k=5)

        # Execute search
        search_results = search_tool._run(question)

        # Build context from search results
        if search_results:
            context_parts = []
            for result in search_results:
                context_parts.append(f"知识库信息：{result.content} \n相似度：{result.score:.3f}")
            context = "\n\n".join(context_parts)
            logger.info(f"Search from KB: {context}") 
        else:
            context = None
            logger.info("No relevant information found in knowledge bases")

        # Update state
        state["search_results"] = search_results
        state["context"] = context

    except VectorSearchError as e:
        logger.warning(f"Vector search error (continuing without context): {e}")
        # 检索失败不影响后续流程，设置为 None，让 LLM 在没有上下文的情况下生成回复
        state["search_results"] = None
        state["context"] = None
        # 不设置 error，让流程继续到 generate_node
    except Exception as e:
        logger.warning(f"Unexpected error in retrieve node (continuing without context): {e}")
        # 检索失败不影响后续流程，设置为 None，让 LLM 在没有上下文的情况下生成回复
        state["search_results"] = None
        state["context"] = None
        # 不设置 error，让流程继续到 generate_node

    return state

