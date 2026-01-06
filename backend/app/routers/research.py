from fastapi import APIRouter, BackgroundTasks, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional
import uuid
import datetime

from app.agents.master import MasterAgent

router = APIRouter(prefix="/api/v1/research", tags=["research"])

# Simple In-Memory Job Store
# structure: { job_id: { "status": str, "logs": [], "result": dict, "created_at": timestamp } }
jobs: Dict[str, Dict[str, Any]] = {}

class ResearchRequest(BaseModel):
    query: str

class ResearchResponse(BaseModel):
    job_id: str
    status: str

class JobStatusResponse(BaseModel):
    job_id: str
    status: str
    logs: list[str]
    result: Optional[dict] = None
    created_at: datetime.datetime

async def run_research_task(job_id: str, query: str):
    """
    Background task wrapper.
    """
    agent = MasterAgent()
    
    async def update_log(msg: str):
        if job_id in jobs:
            jobs[job_id]["logs"].append(f"[{datetime.datetime.now().isoformat()}] {msg}")
    
    try:
        jobs[job_id]["status"] = "running"
        await update_log("Starting research...")
        
        result = await agent.run(query, update_callback=update_log)
        
        jobs[job_id]["result"] = result
        jobs[job_id]["status"] = "completed" if result.get("status") == "completed" else "failed"
        await update_log("Research finished.")
        
    except Exception as e:
        jobs[job_id]["status"] = "failed"
        jobs[job_id]["result"] = {"error": str(e)}
        await update_log(f"Fatal Error: {e}")

@router.post("/start", response_model=ResearchResponse)
async def start_research(request: ResearchRequest, background_tasks: BackgroundTasks):
    job_id = str(uuid.uuid4())
    jobs[job_id] = {
        "status": "pending",
        "logs": [],
        "result": None,
        "created_at": datetime.datetime.now()
    }
    
    background_tasks.add_task(run_research_task, job_id, request.query)
    
    return ResearchResponse(job_id=job_id, status="pending")

@router.get("/status/{job_id}", response_model=JobStatusResponse)
async def get_status(job_id: str):
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs[job_id]
    return JobStatusResponse(
        job_id=job_id,
        status=job["status"],
        logs=job["logs"],
        result=job["result"],
        created_at=job["created_at"]
    )
