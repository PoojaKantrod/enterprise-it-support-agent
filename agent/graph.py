"""
LangGraph workflow — wires all nodes together into a
stateful agent graph with conditional routing.

Flow:
  analyze_query
       │
  retrieve_knowledge
       │
  ┌────┴────────────────────┐
  │ has relevant KB?        │
  YES                       NO
  │                         │
  generate_resolution   handle_no_knowledge
       │
  ┌────┴────────────────────┐
  │ needs escalation?       │
  YES                       NO
  │                         │
  generate_ticket     format_final_response
       │
  format_final_response
"""

from functools import partial
from langgraph.graph import StateGraph, END

from agent.state import AgentState
from agent.nodes import (
    analyze_query,
    retrieve_knowledge,
    generate_resolution,
    handle_no_knowledge,
    generate_ticket,
    format_final_response
)


def route_after_retrieval(state: AgentState) -> str:
    """
    Conditional edge: route based on whether KB results were found.
    """
    if state.get("has_relevant_kb") and state.get("relevance_threshold_met"):
        return "generate_resolution"
    return "handle_no_knowledge"


def route_after_resolution(state: AgentState) -> str:
    """
    Conditional edge: route based on whether escalation is needed.
    """
    if state.get("escalate") or state.get("ticket_required"):
        return "generate_ticket"
    return "format_final_response"


def build_graph(knowledge_base):
    """
    Builds and compiles the LangGraph agent workflow.
    Injects the knowledge_base dependency into retrieve_knowledge.
    """
    # Bind knowledge_base to the retrieve node
    retrieve_node = partial(retrieve_knowledge, knowledge_base=knowledge_base)

    workflow = StateGraph(AgentState)

    # Register nodes
    workflow.add_node("analyze_query", analyze_query)
    workflow.add_node("retrieve_knowledge", retrieve_node)
    workflow.add_node("generate_resolution", generate_resolution)
    workflow.add_node("handle_no_knowledge", handle_no_knowledge)
    workflow.add_node("generate_ticket", generate_ticket)
    workflow.add_node("format_final_response", format_final_response)

    # Entry point
    workflow.set_entry_point("analyze_query")

    # Linear edges
    workflow.add_edge("analyze_query", "retrieve_knowledge")

    # Conditional: did we find relevant KB content?
    workflow.add_conditional_edges(
        "retrieve_knowledge",
        route_after_retrieval,
        {
            "generate_resolution": "generate_resolution",
            "handle_no_knowledge": "handle_no_knowledge"
        }
    )

    # Conditional: does the resolved issue need escalation?
    workflow.add_conditional_edges(
        "generate_resolution",
        route_after_resolution,
        {
            "generate_ticket": "generate_ticket",
            "format_final_response": "format_final_response"
        }
    )

    # No-knowledge path always escalates
    workflow.add_edge("handle_no_knowledge", "generate_ticket")

    # Ticket always goes to final response
    workflow.add_edge("generate_ticket", "format_final_response")

    # Final response ends the graph
    workflow.add_edge("format_final_response", END)

    return workflow.compile()
