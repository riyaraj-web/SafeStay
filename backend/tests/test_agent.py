"""Integration tests for agent graph"""
import pytest
from app.agent.graph import create_agent_graph
from app.agent.state import AgentState


@pytest.mark.asyncio
async def test_agent_basic_flow():
    """Test basic agent execution flow"""
    graph = create_agent_graph()
    
    initial_state: AgentState = {
        "run_id": 1,
        "user_id": 1,
        "messages": [],
        "goal": "Find a PG in Sector 62 under 12000",
        "constraints": {},
        "plan": [],
        "tool_calls": [],
        "tool_outputs": [],
        "critic_loops": 0,
        "unsupported_claims": [],
        "final_response": None,
        "needs_approval": False,
        "approval_granted": False,
        "error": None,
    }
    
    # Run agent
    final_state = await graph.ainvoke(initial_state)
    
    # Verify execution
    assert final_state is not None
    assert len(final_state["messages"]) > 0
    assert "constraints" in final_state
    

@pytest.mark.asyncio
async def test_intent_parser():
    """Test intent parsing"""
    from app.agent.nodes import intent_parser_node
    
    state: AgentState = {
        "run_id": 1,
        "user_id": 1,
        "messages": [],
        "goal": "Find safe PG for female in Sector 62 under ₹15000 with WiFi",
        "constraints": {},
        "plan": [],
        "tool_calls": [],
        "tool_outputs": [],
        "critic_loops": 0,
        "unsupported_claims": [],
        "final_response": None,
        "needs_approval": False,
        "approval_granted": False,
        "error": None,
    }
    
    result = await intent_parser_node(state)
    
    assert "constraints" in result
    # Mock LLM may return basic constraints
    assert result["constraints"] is not None


@pytest.mark.asyncio
async def test_planner():
    """Test planning node"""
    from app.agent.nodes import planner_node
    
    state: AgentState = {
        "run_id": 1,
        "user_id": 1,
        "messages": [],
        "goal": "Find safe PG in Sector 62",
        "constraints": {"sector": "Sector 62", "budget_max": 12000},
        "plan": [],
        "tool_calls": [],
        "tool_outputs": [],
        "critic_loops": 0,
        "unsupported_claims": [],
        "final_response": None,
        "needs_approval": False,
        "approval_granted": False,
        "error": None,
    }
    
    result = await planner_node(state)
    
    assert "plan" in result
    assert isinstance(result["plan"], list)


@pytest.mark.asyncio
async def test_critic_loop_limit():
    """Test critic loop enforcement"""
    from app.agent.nodes import critic_node
    
    state: AgentState = {
        "run_id": 1,
        "user_id": 1,
        "messages": [],
        "goal": "Test",
        "constraints": {},
        "plan": [],
        "tool_calls": [],
        "tool_outputs": [{"tool": "search_listings", "output": {"listings": []}}],
        "critic_loops": 3,  # At max
        "unsupported_claims": [],
        "final_response": None,
        "needs_approval": False,
        "approval_granted": False,
        "error": None,
    }
    
    result = await critic_node(state)
    
    # Should not increment further
    assert result.get("critic_loops", 0) <= 3
    assert isinstance(result.get("unsupported_claims", []), list)


@pytest.mark.asyncio
async def test_responder_explains_empty_search_results():
    """Empty search results should not be presented as recommendations."""
    from app.agent.nodes import responder_node

    state: AgentState = {
        "run_id": 1,
        "user_id": 1,
        "messages": [],
        "goal": "Find a PG in Sector 56",
        "constraints": {},
        "plan": [],
        "tool_calls": [{"tool": "search_listings"}],
        "tool_outputs": [{"tool": "search_listings", "output": {"listings": []}}],
        "critic_loops": 0,
        "unsupported_claims": [],
        "final_response": None,
        "needs_approval": False,
        "approval_granted": False,
        "error": None,
    }

    result = await responder_node(state)

    assert result["final_response"]["listings"] == []
    assert "No listings matched your search" in result["final_response"]["message"]
