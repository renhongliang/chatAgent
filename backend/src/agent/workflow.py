"""LangGraph workflow for agent"""

import logging
from typing import Literal

from langgraph.graph import END, START, StateGraph

from src.agent.nodes.error_node import error_node
from src.agent.nodes.generate_node import generate_node
from src.agent.nodes.retrieve_node import retrieve_node
from src.agent.state import AgentState

logger = logging.getLogger(__name__)


def should_continue(state: AgentState) -> Literal["generate", "error"]:
    """Conditional edge: continue to generate or handle error"""
    if state.get("error"):
        return "error"
    return "generate"


def create_agent_workflow():
    """Create LangGraph workflow for agent"""

    # Create StateGraph
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("retrieve", retrieve_node)
    workflow.add_node("generate", generate_node)
    workflow.add_node("error", error_node)

    # Define edges
    workflow.add_edge(START, "retrieve")
    workflow.add_conditional_edges(
        "retrieve",
        should_continue,
        {
            "generate": "generate",
            "error": "error",
        },
    )
    workflow.add_edge("generate", END)
    workflow.add_edge("error", END)

    # Compile workflow
    app = workflow.compile()

    logger.info("Agent workflow created successfully")
    return app


# Global workflow instance
agent_workflow = create_agent_workflow()

