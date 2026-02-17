from langgraph.graph import StateGraph, END

from src.state import AdvisorState
from src.agents import (
    context_agent,
    product_agent,
    safety_agent,
    recommendation_agent,
)


def create_graph():
    graph = StateGraph(AdvisorState)

    graph.add_node("context", context_agent)
    graph.add_node("product", product_agent)
    graph.add_node("safety", safety_agent)
    graph.add_node("recommendation", recommendation_agent)

    graph.set_entry_point("context")
    graph.add_edge("context", "product")
    graph.add_edge("product", "safety")
    graph.add_edge("safety", "recommendation")
    graph.add_edge("recommendation", END)

    return graph.compile()


def run_advisor(user_input: str, graph=None) -> dict:
    if graph is None:
        graph = create_graph()
    initial: AdvisorState = {"user_input": user_input}
    final_state = graph.invoke(initial)
    return final_state
