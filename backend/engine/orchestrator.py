"""
orchestrator.py
----------------
The LangGraph StateGraph orchestrator with execution tracing.

Flow:
  User Input → Planner → Memory → Router → Agent (with retry) → Router → ... → Done

Production features:
- Execution tracing (per-node timing)
- Singleton graph with reset support
"""

import asyncio
from langgraph.graph import StateGraph, END

from engine.state import AgentState
from engine.nodes import (
    researcher_node,
    code_writer_node,
    analysis_node,
    summarizer_node,
    router_node,
    route_to_agent,
    memory_node,
)
from agents.planner_agent import planner_node
from utils.logger import log_info, log_error, start_trace, get_trace, add_trace_entry, execution_timer


def build_agent_graph():
    """Build the LangGraph StateGraph with all nodes and edges."""
    graph = StateGraph(AgentState)

    # Nodes
    graph.add_node("planner", planner_node)
    graph.add_node("memory", memory_node)
    graph.add_node("router", router_node)
    graph.add_node("researcher", researcher_node)
    graph.add_node("code_writer", code_writer_node)
    graph.add_node("analysis", analysis_node)
    graph.add_node("summarizer", summarizer_node)

    # Entry
    graph.set_entry_point("planner")

    # Edges
    graph.add_edge("planner", "memory")
    graph.add_edge("memory", "router")
    graph.add_conditional_edges(
        "router",
        route_to_agent,
        {
            "researcher": "researcher",
            "code_writer": "code_writer",
            "analysis": "analysis",
            "summarizer": "summarizer",
            "done": END,
        }
    )
    graph.add_edge("researcher", "router")
    graph.add_edge("code_writer", "router")
    graph.add_edge("analysis", "router")
    graph.add_edge("summarizer", "router")

    return graph.compile()


_graph = None

def get_graph():
    global _graph
    if _graph is None:
        _graph = build_agent_graph()
    return _graph


async def run_agent_graph(user_input: str) -> dict:
    """
    Execute the full agentic pipeline with execution tracing.
    Returns: plan, context, final_output, trace
    """
    log_info(f"=== Starting Agentic Flow ===")
    log_info(f"Goal: {user_input[:100]}...")

    # Start execution trace
    trace = start_trace()
    add_trace_entry("orchestrator", "started", 0, user_input[:100])

    graph = get_graph()

    initial_state: AgentState = {
        "user_input": user_input,
        "plan": [],
        "current_task_id": None,
        "context": {},
        "final_output": None,
        "error": None,
        "memory_context": None,
    }

    try:
        with execution_timer("total_execution") as timer:
            final_state = await asyncio.to_thread(graph.invoke, initial_state)

        completed = sum(1 for t in final_state.get("plan", []) if t["status"] == "done")
        failed = sum(1 for t in final_state.get("plan", []) if t["status"] == "failed")
        total = len(final_state.get("plan", []))

        add_trace_entry("orchestrator", "completed", timer.duration_ms,
                        f"{completed}/{total} done, {failed} failed")

        log_info(f"=== Agentic Flow Complete ({completed}/{total} tasks, {timer.duration_ms:.0f}ms) ===")

        return {
            "plan": final_state.get("plan", []),
            "context": final_state.get("context", {}),
            "final_output": final_state.get("final_output", ""),
            "trace": trace.get_summary(),
        }

    except Exception as e:
        add_trace_entry("orchestrator", "error", 0, str(e)[:100])
        log_error(f"Agentic flow failed: {e}")
        raise
