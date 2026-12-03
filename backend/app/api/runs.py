"""Agent runs routes"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List
from pydantic import BaseModel
from datetime import datetime

from app.core.database import get_db
from app.models import AgentRun, AgentStep, ToolCall, User
from app.api.auth import get_current_user, get_admin_user

router = APIRouter()


class RunSummary(BaseModel):
    """Run summary"""
    id: int
    goal: str
    status: str
    total_tool_calls: int
    total_tokens: int
    estimated_cost: float
    duration_seconds: float | None
    created_at: datetime
    completed_at: datetime | None


class RunDetail(RunSummary):
    """Detailed run info"""
    constraints: dict | None
    final_response: dict | None
    error_message: str | None


class RunListResponse(BaseModel):
    """Run list response"""
    runs: List[RunSummary]
    total: int
    page: int
    page_size: int


@router.get("/", response_model=RunListResponse)
async def get_runs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get user's agent runs"""
    query = select(AgentRun).where(AgentRun.user_id == current_user.id).order_by(AgentRun.created_at.desc())
    
    # Count
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0
    
    # Paginate
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    runs = result.scalars().all()
    
    return RunListResponse(
        runs=[
            RunSummary(
                id=r.id,
                goal=r.goal,
                status=r.status.value,
                total_tool_calls=r.total_tool_calls,
                total_tokens=r.total_tokens,
                estimated_cost=r.estimated_cost,
                duration_seconds=r.duration_seconds,
                created_at=r.created_at,
                completed_at=r.completed_at
            )
            for r in runs
        ],
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/{run_id}", response_model=RunDetail)
async def get_run(
    run_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get single run details"""
    result = await db.execute(
        select(AgentRun).where(
            AgentRun.id == run_id,
            AgentRun.user_id == current_user.id
        )
    )
    run = result.scalar_one_or_none()
    
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    return RunDetail(
        id=run.id,
        goal=run.goal,
        status=run.status.value,
        total_tool_calls=run.total_tool_calls,
        total_tokens=run.total_tokens,
        estimated_cost=run.estimated_cost,
        duration_seconds=run.duration_seconds,
        created_at=run.created_at,
        completed_at=run.completed_at,
        constraints=run.constraints,
        final_response=run.final_response,
        error_message=run.error_message
    )


@router.get("/{run_id}/steps")
async def get_run_steps(
    run_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all steps for a run"""
    # Verify ownership
    run_result = await db.execute(
        select(AgentRun).where(
            AgentRun.id == run_id,
            AgentRun.user_id == current_user.id
        )
    )
    if not run_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Run not found")
    
    # Get steps
    result = await db.execute(
        select(AgentStep).where(AgentStep.run_id == run_id).order_by(AgentStep.step_number)
    )
    steps = result.scalars().all()
    
    return {
        "steps": [
            {
                "id": s.id,
                "step_number": s.step_number,
                "step_type": s.step_type,
                "input_data": s.input_data,
                "output_data": s.output_data,
                "duration_ms": s.duration_ms,
                "tokens_used": s.tokens_used,
                "created_at": s.created_at
            }
            for s in steps
        ]
    }


@router.get("/{run_id}/tools")
async def get_run_tools(
    run_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all tool calls for a run"""
    # Verify ownership
    run_result = await db.execute(
        select(AgentRun).where(
            AgentRun.id == run_id,
            AgentRun.user_id == current_user.id
        )
    )
    if not run_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Run not found")
    
    # Get tool calls
    result = await db.execute(
        select(ToolCall).where(ToolCall.run_id == run_id).order_by(ToolCall.created_at)
    )
    tools = result.scalars().all()
    
    return {
        "tool_calls": [
            {
                "id": t.id,
                "tool_name": t.tool_name,
                "input_params": t.input_params,
                "output_result": t.output_result,
                "success": t.success,
                "error_message": t.error_message,
                "duration_ms": t.duration_ms,
                "cache_hit": t.cache_hit,
                "created_at": t.created_at
            }
            for t in tools
        ]
    }
