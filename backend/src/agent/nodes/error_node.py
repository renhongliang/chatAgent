"""Error handling node"""

import logging

from src.agent.state import AgentState

logger = logging.getLogger(__name__)


def error_node(state: AgentState) -> AgentState:
    """Handle errors and generate user-friendly error message"""
    error_type = state.get("error_type", "UNKNOWN_ERROR")
    error_message = state.get("error", "发生未知错误")

    logger.error(f"Error in agent workflow: {error_type} - {error_message}")

    # Generate user-friendly error message based on error type
    if error_type == "MODEL_ERROR":
        user_message = (
            "抱歉，AI模型暂时不可用。请检查模型配置或稍后重试。"
            "您可以在设置中切换其他模型。"
        )
    elif error_type == "VECTOR_SEARCH_ERROR":
        user_message = (
            "抱歉，查询知识库时发生错误。请稍后重试。"
            "如果问题持续存在，请联系技术支持。"
        )
    elif error_type == "RETRIEVE_ERROR":
        user_message = "抱歉，检索信息时发生错误。请稍后重试。"
    else:
        user_message = "抱歉，处理您的请求时发生错误。请稍后重试。"

    # Update state with error response
    state["response"] = user_message
    state["error"] = error_message  # Keep original error for logging

    return state

