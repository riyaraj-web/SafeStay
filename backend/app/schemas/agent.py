"""Agent-related schemas"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any, Literal
from datetime import datetime


class Constraints(BaseModel):
    """Parsed user constraints"""
    area: Optional[str] = None
    sector: Optional[str] = None
    budget_min: Optional[int] = None
    budget_max: Optional[int] = None
    gender: Optional[Literal["male", "female", "any"]] = None
    room_type: Optional[str] = None
    shift_timing: Optional[str] = None  # day, night, flexible
    amenities: List[str] = []
    safety_priority: bool = False


class AgentRunRequest(BaseModel):
    """Request to run agent"""
    goal: str = Field(..., min_length=10, max_length=500)


class ToolCallInfo(BaseModel):
    """Tool call information"""
    tool_name: str
    input_params: Dict[str, Any]
    output_result: Optional[Dict[str, Any]] = None
    success: bool = True
    error_message: Optional[str] = None
    duration_ms: float = 0
    cache_hit: bool = False


class AgentStepEvent(BaseModel):
    """SSE event for agent step"""
    run_id: int
    step_number: int
    step_type: Literal["intent", "plan", "tool", "critic", "response", "approval_required"]
    data: Dict[str, Any]
    timestamp: datetime


class AgentRunResponse(BaseModel):
    """Agent run summary"""
    id: int
    status: str
    goal: str
    constraints: Optional[Dict[str, Any]]
    total_tool_calls: int
    total_tokens: int
    estimated_cost: float
    duration_seconds: Optional[float]
    final_response: Optional[Dict[str, Any]]
    created_at: datetime
    completed_at: Optional[datetime]


class ApprovalRequest(BaseModel):
    """Human approval request"""
    run_id: int
    action: str
    details: Dict[str, Any]


class ApprovalResponse(BaseModel):
    """Human approval response"""
    approved: bool
    feedback: Optional[str] = None
