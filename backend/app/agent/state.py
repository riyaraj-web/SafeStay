"""Agent state definition"""
from typing import TypedDict, List, Dict, Any, Optional


class AgentState(TypedDict):
    """State for the SafeStay agent graph"""
    # Run metadata
    run_id: int
    user_id: int
    
    # Conversation
    messages: List[Dict[str, str]]
    goal: str
    
    # Parsed intent
    constraints: Dict[str, Any]
    
    # Planning
    plan: List[Dict[str, Any]]
    
    # Execution
    tool_calls: List[Dict[str, Any]]
    tool_outputs: List[Dict[str, Any]]
    
    # Critic
    critic_loops: int
    unsupported_claims: List[str]
    
    # Response
    final_response: Optional[Dict[str, Any]]
    
    # Human approval
    needs_approval: bool
    approval_granted: bool
    approval_message: Optional[str]
    
    # Error handling
    error: Optional[str]
