"""
schemas.py
-----------
Pydantic models for API request/response validation.
FastAPI uses these natively for automatic validation and docs.
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


# ===========================
# REQUEST MODELS
# ===========================

class AgentStep(BaseModel):
    """A single agent step in a flow pipeline."""
    agent: str = Field(..., description="Agent type: researcher, summarizer, code_writer, analysis, custom")
    instructions: Optional[str] = Field(None, description="Custom instructions for this agent step")


class FlowRequest(BaseModel):
    """Request to run a manual sequential flow (backward compat)."""
    prompt: str = Field(..., min_length=1, description="User's input prompt")
    agents: List[AgentStep] = Field(..., min_length=1, description="Ordered list of agents to execute")
    mode: str = Field("sequential", description="Execution mode: sequential")


class AgenticRequest(BaseModel):
    """Request to run the autonomous agentic flow (planner + orchestrator)."""
    prompt: str = Field(..., min_length=1, description="User's goal — planner will decompose this into tasks")


# ===========================
# RESPONSE MODELS
# ===========================

class AgentResult(BaseModel):
    """Result from a single agent execution."""
    agent: str
    role: str
    goal: str
    output: Dict[str, Any]


class FlowResponse(BaseModel):
    """Response from manual flow execution."""
    ok: bool = True
    pipeline_result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class ToolCallResult(BaseModel):
    """Record of a tool call made by an agent."""
    tool_name: str = ""
    tool_input: str = ""
    tool_output: str = ""


class TaskResult(BaseModel):
    """A single task in the agentic plan."""
    id: str
    description: str
    agent: str
    status: str  # pending, running, done, failed
    result: Optional[str] = None
    tool_calls: List[ToolCallResult] = []


class TraceEntry(BaseModel):
    """A single entry in the execution trace."""
    node: str
    status: str
    duration_ms: float = 0
    details: str = ""
    timestamp: str = ""


class ExecutionTraceResult(BaseModel):
    """Full execution trace for observability."""
    start_time: str = ""
    total_duration_ms: float = 0
    node_count: int = 0
    entries: List[TraceEntry] = []


class AgenticResponse(BaseModel):
    """Response from autonomous agentic execution."""
    ok: bool = True
    plan: List[TaskResult] = []
    results: Dict[str, Any] = {}
    final_output: Optional[str] = None
    error: Optional[str] = None
    trace: Optional[ExecutionTraceResult] = None

