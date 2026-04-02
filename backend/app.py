"""
app.py
-------
FastAPI entry point for the Agentic AI Platform.

Endpoints:
  POST /api/run_flow      — Manual sequential pipeline (backward compat)
  POST /api/run_agentic   — Autonomous planner + orchestrator (LangGraph)
  GET  /api/status         — LLM provider info
  GET  /docs              — Auto-generated Swagger UI
"""

import os
from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from models.schemas import FlowRequest, FlowResponse, AgenticRequest, AgenticResponse
from engine.pipeline_builder import build_pipeline
from engine.flow_executor import execute_flow
from config.llm_config import get_provider_info
from utils.logger import log_info, log_error

app = FastAPI(
    title="Agentic AI Platform",
    description="Multi-agent orchestration with LangChain + LangGraph",
    version="3.0.0",
)

# CORS — allow frontend dev server
cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:5174,http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================
# MANUAL FLOW (backward compat)
# ============================================
@app.post("/api/run_flow", response_model=FlowResponse)
async def run_flow(request: FlowRequest):
    """
    Run a manual sequential pipeline of agents.
    This is the original flow — user picks agents, they run in order.
    """
    try:
        payload = request.model_dump()
        pipeline = build_pipeline(payload)
        result = execute_flow(
            pipeline,
            user_input=request.prompt,
            execution_mode=request.mode
        )
        log_info(f"Flow executed: {len(request.agents)} agents, mode={request.mode}")
        return FlowResponse(ok=True, pipeline_result=result)

    except Exception as e:
        log_error(f"Flow execution failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================
# AGENTIC FLOW (LangGraph orchestrator)
# ============================================
@app.post("/api/run_agentic", response_model=AgenticResponse)
async def run_agentic(request: AgenticRequest):
    """
    Run the autonomous agentic flow:
    1. Planner decomposes user goal into tasks
    2. Orchestrator routes tasks to appropriate agents
    3. Each agent executes and updates shared state
    4. Results are aggregated and returned
    """
    try:
        from engine.orchestrator import run_agent_graph

        result = await run_agent_graph(request.prompt)
        log_info(f"Agentic flow completed for prompt: {request.prompt[:50]}...")
        return AgenticResponse(
            ok=True,
            plan=result.get("plan", []),
            results=result.get("context", {}),
            final_output=result.get("final_output"),
            trace=result.get("trace"),
        )

    except Exception as e:
        log_error(f"Agentic flow failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================
# STATUS / HEALTH
# ============================================
@app.get("/api/status")
async def status():
    """Returns current LLM provider info, memory stats, and health status."""
    try:
        from memory.memory_manager import get_memory_manager
        memory = get_memory_manager()
        memory_stats = memory.get_stats()
    except Exception:
        memory_stats = {"session_entries": 0, "long_term_docs": 0}

    return {
        "status": "running",
        "llm": get_provider_info(),
        "memory": memory_stats,
        "tools": ["web_search", "calculator", "code_executor"],
    }


# ============================================
# MEMORY ENDPOINTS
# ============================================
@app.get("/api/memory/status")
async def memory_status():
    """Returns memory statistics."""
    from memory.memory_manager import get_memory_manager
    memory = get_memory_manager()
    return memory.get_stats()


@app.post("/api/memory/clear")
async def memory_clear():
    """Clear all memory (session + long-term)."""
    from memory.memory_manager import get_memory_manager
    memory = get_memory_manager()
    memory.clear_all()
    return {"ok": True, "message": "All memory cleared"}


# ============================================
# DEV SERVER
# ============================================
if __name__ == "__main__":
    import uvicorn
    host = os.getenv("APP_HOST", "0.0.0.0")
    port = int(os.getenv("APP_PORT", "8000"))
    uvicorn.run("app:app", host=host, port=port, reload=True)
