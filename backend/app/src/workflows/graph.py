from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from src.memory.checkpointer import get_checkpointer
from src.workflows.edges import route_after_planner
from src.workflows.nodes import (
    clarification_node,
    plan_ready_node,
    planner_node,
    response_node,
)
from src.workflows.state import TravelState


def build_travel_graph() -> CompiledStateGraph:
    """Build and compile the travel planning workflow."""

    graph = StateGraph(TravelState)

    graph.add_node("planner_node", planner_node)
    graph.add_node("clarification_node", clarification_node)
    graph.add_node("plan_ready_node", plan_ready_node)
    graph.add_node("response_node", response_node)

    graph.add_edge(START, "planner_node")

    graph.add_conditional_edges(
        "planner_node",
        route_after_planner,
        {
            "clarification": "clarification_node",
            "plan_ready": "plan_ready_node",
        },
    )

    graph.add_edge("clarification_node", END)
    graph.add_edge("plan_ready_node", "response_node")
    graph.add_edge("response_node", END)

    return graph.compile(checkpointer=get_checkpointer())
