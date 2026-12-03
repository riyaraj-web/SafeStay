"""LangGraph agent graph definition."""
from langgraph.graph import StateGraph, END
from app.agent.state import AgentState
from app.agent.nodes import (
    intent_parser_node,
    planner_node,
    tool_executor_node,
    critic_node,
    responder_node,
    human_approval_node
)
from app.core.config import settings


def should_replan(state: AgentState) -> str:
    """Re-plan once for unsupported claims, up to the configured loop limit."""
    return "planner" if state.get("unsupported_claims") and state.get("critic_loops", 0) < settings.max_critic_loops else "responder"


def needs_approval(state: AgentState) -> str:
    """Pause the graph before outbound actions unless approval was already granted."""
    if state.get("needs_approval") and not state.get("approval_granted"):
        return "human_approval"
    return END


def create_agent_graph():
    """Create and compile the SafeStay graph."""
    workflow = StateGraph(AgentState)
    workflow.add_node("intent_parser", intent_parser_node)
    workflow.add_node("planner", planner_node)
    workflow.add_node("tool_executor", tool_executor_node)
    workflow.add_node("critic", critic_node)
    workflow.add_node("responder", responder_node)
    workflow.add_node("human_approval", human_approval_node)
    workflow.set_entry_point("intent_parser")
    workflow.add_edge("intent_parser", "planner")
    workflow.add_edge("planner", "tool_executor")
    workflow.add_edge("tool_executor", "critic")
    workflow.add_conditional_edges("critic", should_replan, {"planner": "planner", "responder": "responder"})
    workflow.add_conditional_edges("responder", needs_approval, {"human_approval": "human_approval", END: END})
    workflow.add_edge("human_approval", END)
    return workflow.compile()
