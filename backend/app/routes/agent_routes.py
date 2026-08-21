import json
import logging
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import AgentRunRequest
from app.models import AgentRun
from app.agent.core import run_agent_stream

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/agent", tags=["agent"])

@router.post("/run")
async def run_agent(request: AgentRunRequest, db: Session = Depends(get_db)):
    """SSE streaming endpoint for real-time step-by-step agent execution."""
    return StreamingResponse(
        run_agent_stream(db, request.session_id, request.prompt),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )

@router.get("/runs")
def list_agent_runs(
    session_id: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    query = db.query(AgentRun)
    if session_id:
        query = query.filter(AgentRun.session_id == session_id)
    total = query.count()
    runs = query.order_by(AgentRun.created_at.desc()).offset(offset).limit(limit).all()
    
    result = []
    for r in runs:
        plan_trace = []
        tool_calls = []
        if r.plan_trace:
            try:
                plan_trace = json.loads(r.plan_trace)
            except (json.JSONDecodeError, TypeError) as e:
                logger.warning(f"Failed to deserialize plan_trace for run {r.id}: {e}")
        if r.tool_calls:
            try:
                tool_calls = json.loads(r.tool_calls)
            except (json.JSONDecodeError, TypeError) as e:
                logger.warning(f"Failed to deserialize tool_calls for run {r.id}: {e}")
        
        result.append({
            "id": r.id,
            "session_id": r.session_id,
            "input_prompt": r.input_prompt,
            "plan_trace": plan_trace,
            "tool_calls": tool_calls,
            "final_output": r.final_output,
            "confidence": r.confidence,
            "status": r.status,
            "step_count": r.step_count,
            "execution_time_ms": r.execution_time_ms,
            "created_at": r.created_at.isoformat() if r.created_at else None
        })
    return {"total": total, "items": result}

@router.get("/runs/{run_id}")
def get_agent_run(run_id: int, db: Session = Depends(get_db)):
    r = db.query(AgentRun).filter(AgentRun.id == run_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Agent run not found")
    
    plan_trace = []
    tool_calls = []
    if r.plan_trace:
        try:
            plan_trace = json.loads(r.plan_trace)
        except (json.JSONDecodeError, TypeError) as e:
            logger.warning(f"Failed to deserialize plan_trace for run {r.id}: {e}")
    if r.tool_calls:
        try:
            tool_calls = json.loads(r.tool_calls)
        except (json.JSONDecodeError, TypeError) as e:
            logger.warning(f"Failed to deserialize tool_calls for run {r.id}: {e}")
    
    return {
        "id": r.id,
        "session_id": r.session_id,
        "input_prompt": r.input_prompt,
        "plan_trace": plan_trace,
        "tool_calls": tool_calls,
        "final_output": r.final_output,
        "confidence": r.confidence,
        "status": r.status,
        "step_count": r.step_count,
        "execution_time_ms": r.execution_time_ms,
        "created_at": r.created_at.isoformat() if r.created_at else None
    }
