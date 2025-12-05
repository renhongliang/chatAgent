"""Response generation node"""

import logging
from uuid import uuid4

from langchain_core.language_models import BaseChatModel

from src.agent.state import AgentState
from src.lib.errors import ModelError
from src.lib.model_factory import model_factory
from src.prompt.rag_prompt import rag_prompt_template, simple_prompt_template

logger = logging.getLogger(__name__)


def generate_node(state: AgentState) -> AgentState:
    """Generate response using LLM"""
    try:
        question = state["question"]
        context = state.get("context")
        model_type = state.get("model_type", "deepseek")  # Default model

        logger.info(f"Generating response using model: {model_type}")

        # Get model instance
        try:
            model: BaseChatModel = model_factory.create_model(model_type=model_type)
        except ModelError as e:
            logger.error(f"Model error: {e}")
            state["error"] = f"模型不可用: {str(e)}"
            state["error_type"] = "MODEL_ERROR"
            return state

        # Get chat history from state
        chat_history = state.get("chat_history") or []

        # Select prompt template based on context availability
        if context:
            prompt = rag_prompt_template
            prompt_vars = {"context": context, "question": question, "chat_history": chat_history}
        else:
            prompt = simple_prompt_template
            prompt_vars = {"question": question, "chat_history": chat_history}

        # Generate response
        chain = prompt | model
        logger.info(f"Prompt: {prompt_vars}")
        response = chain.invoke(prompt_vars)

        # Extract content from response
        if hasattr(response, "content"):
            response_text = response.content
        else:
            response_text = str(response)

        # Update state
        state["response"] = response_text
        state["message_id"] = uuid4()

        logger.info(f"Response generated successfully (length: {len(response_text)})")

        return state

    except ModelError as e:
        logger.error(f"Model error: {e}")
        state["error"] = f"模型错误: {str(e)}"
        state["error_type"] = "MODEL_ERROR"
        return state
    except Exception as e:
        logger.error(f"Unexpected error in generate node: {e}")
        state["error"] = f"生成回复时发生错误: {str(e)}"
        state["error_type"] = "GENERATE_ERROR"
        return state

