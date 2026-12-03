"""Agent interaction routes with Server-Sent Events."""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
import json
import asyncio
import time
from datetime import datetime

from app.core.database import get_db
from app.models import User, AgentRun, AgentStep, ToolCall, RunStatus
from app.api.auth import get_current_user
from app.agent.graph import create_agent_graph
from app.agent.state import AgentState

router = APIRouter()


class AgentRunRequest(BaseModel):
    goal: str


class ApprovalResponse(BaseModel):
    approved: bool
    feedback: str | None = None


async def event_generator(run_id: int, user_id: int, goal: str, db: AsyncSession):
    started = time.monotonic()
    graph = create_agent_graph()
    final_state: AgentState = {
        "run_id": run_id, "user_id": user_id, "messages": [], "goal": goal,
        "constraints": {}, "plan": [], "tool_calls": [], "tool_outputs": [],
        "critic_loops": 0, "unsupported_claims": [], "final_response": None,
        "needs_approval": False, "approval_granted": False,
        "approval_message": None, "error": None,
    }
    try:
        run_result = await db.execute(select(AgentRun).where(AgentRun.id == run_id))
        run = run_result.scalar_one()
        run.status = RunStatus.RUNNING
        await db.commit()

        step_number = 0
        async for event in graph.astream(final_state):
            for node_name, node_output in event.items():
                step_number += 1
                step = AgentStep(
                    run_id=run_id,
                    step_number=step_number,
                    step_type=node_name,
                    input_data={"goal": goal} if node_name == "intent_parser" else final_state,
                    output_data=node_output,
                    duration_ms=round(time.monotonic() - started, 3) * 1000,
                    tokens_used=len(json.dumps(node_output, default=str).split()),
                )
                db.add(step)
                await db.flush()
                for call in node_output.get("tool_calls", []):
                    db.add(ToolCall(
                        run_id=run_id,
                        step_id=step.id,
                        tool_name=call.get("tool", "unknown"),
                        input_params=call.get("input", {}),
                        output_result=next((
                            o.get("output") for o in final_state.get("tool_outputs", [])
                            if o.get("tool") == call.get("tool")
                        ), None),
                        success="error" not in call,
                        error_message=call.get("error"),
                        duration_ms=0.0,
                    ))
                final_state.update({k: v for k, v in node_output.items() if k in final_state})
                event_type = {
                    "intent_parser": "plan", "planner": "plan", "tool_executor": "tool_call",
                    "critic": "critic", "responder": "final", "human_approval": "approval",
                }.get(node_name, "step")
                payload = {"type": event_type, "node": node_name, "data": node_output,
                           "timestamp": datetime.utcnow().isoformat()}
                yield f"data: {json.dumps(payload, default=str)}\n\n"
                await asyncio.sleep(0.01)

        elapsed = round(time.monotonic() - started, 3)
        run.status = RunStatus.COMPLETED if not final_state.get("error") else RunStatus.FAILED
        run.completed_at = datetime.utcnow()
        run.final_response = final_state.get("final_response")
        run.constraints = final_state.get("constraints")
        run.total_tool_calls = len(final_state.get("tool_calls", []))
        run.total_tokens = len(goal.split()) + len(json.dumps(final_state.get("final_response", {})).split())
        run.duration_seconds = elapsed
        run.estimated_cost = round(run.total_tokens * 0.00000015, 6)
        run.error_message = final_state.get("error")
        await db.commit()

        yield f"data: {json.dumps({'type':'complete','data':{'run_id':run_id,'status':run.status.value,'final_response':run.final_response},'timestamp':datetime.utcnow().isoformat()}, default=str)}\n\n"
    except Exception as exc:
        yield f"data: {json.dumps({'type':'error','data':{'message':'Agent execution failed'},'timestamp':datetime.utcnow().isoformat()})}\n\n"
        result = await db.execute(select(AgentRun).where(AgentRun.id == run_id))
        run = result.scalar_one_or_none()
        if run:
            run.status = RunStatus.FAILED
            run.error_message = "Agent execution failed"
            run.completed_at = datetime.utcnow()
            await db.commit()


@router.post("/run")
async def start_agent_run(request: AgentRunRequest, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    run = AgentRun(user_id=current_user.id, goal=request.goal, status=RunStatus.RUNNING)
    db.add(run)
    await db.commit()
    await db.refresh(run)
    return StreamingResponse(event_generator(run.id, current_user.id, request.goal, db), media_type="text/event-stream", headers={"Cache-Control":"no-cache","Connection":"keep-alive","X-Accel-Buffering":"no"})


@router.post("/approve/{run_id}")
async def approve_action(run_id: int, response: ApprovalResponse, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    result = await db.execute(select(AgentRun).where(AgentRun.id == run_id, AgentRun.user_id == current_user.id))
    run = result.scalar_one_or_none()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    from app.core.redis_client import redis_client
    await redis_client.set_json(f"approval:{run_id}", {"approved": response.approved, "feedback": response.feedback}, expire=300)
    return {"message":"Approval recorded", "approved":response.approved}
