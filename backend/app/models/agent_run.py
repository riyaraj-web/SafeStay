"""Agent run tracking models"""
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey, JSON, Enum
from sqlalchemy.sql import func
import enum

from app.core.database import Base


class RunStatus(str, enum.Enum):
    """Agent run status"""
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    TIMEOUT = "timeout"
    CANCELLED = "cancelled"


class AgentRun(Base):
    """Agent run model - tracks full execution"""
    __tablename__ = "agent_runs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Input
    goal = Column(Text, nullable=False)
    constraints = Column(JSON)  # Parsed constraints
    
    # Status
    status = Column(Enum(RunStatus), default=RunStatus.RUNNING, nullable=False, index=True)
    
    # Metrics
    total_tool_calls = Column(Integer, default=0)
    total_tokens = Column(Integer, default=0)
    estimated_cost = Column(Float, default=0.0)
    duration_seconds = Column(Float)
    
    # Results
    final_response = Column(JSON)  # Ranked listings with explanations
    
    # Metadata
    error_message = Column(Text)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True))


class AgentStep(Base):
    """Individual step in agent execution"""
    __tablename__ = "agent_steps"
    
    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(Integer, ForeignKey("agent_runs.id", ondelete="CASCADE"), nullable=False, index=True)
    
    step_number = Column(Integer, nullable=False)
    step_type = Column(String(50), nullable=False)  # intent, plan, tool, critic, response
    
    # Data
    input_data = Column(JSON)
    output_data = Column(JSON)
    
    # Metrics
    duration_ms = Column(Float)
    tokens_used = Column(Integer, default=0)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ToolCall(Base):
    """Tool call tracking"""
    __tablename__ = "tool_calls"
    
    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(Integer, ForeignKey("agent_runs.id", ondelete="CASCADE"), nullable=False, index=True)
    step_id = Column(Integer, ForeignKey("agent_steps.id", ondelete="CASCADE"), nullable=True)
    
    tool_name = Column(String(100), nullable=False, index=True)
    
    # I/O
    input_params = Column(JSON, nullable=False)
    output_result = Column(JSON)
    
    # Status
    success = Column(Boolean, nullable=False)
    error_message = Column(Text)
    
    # Metrics
    duration_ms = Column(Float)
    cache_hit = Column(Boolean, default=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
