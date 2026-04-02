"""
nodes.py
---------
LangGraph node functions — each agent is wrapped as a graph node.

Production features (Phase 4):
- Retry logic (up to 2 retries on LLM failure)
- Per-agent execution timing
- Output guardrails (length, content, safety)
- Memory storage with error isolation
- Execution trace tracking
"""

import time
from engine.state import AgentState, Task
from engine.agent_registry import AgentRegistry
from memory.memory_manager import get_memory_manager
from utils.logger import log_info, log_error, log_warning, execution_timer, add_trace_entry
from utils.guardrails import validate_agent_output, check_execution_budget

# Shared registry instance
_registry = AgentRegistry()

MAX_RETRIES = 2


def _get_current_task(state: AgentState) -> dict | None:
    """Find the current running task in the plan."""
    task_id = state.get("current_task_id")
    if not task_id:
        return None
    for task in state.get("plan", []):
        if task["id"] == task_id:
            return task
    return None


def _run_agent_node(state: AgentState, agent_type: str) -> dict:
    """
    Generic agent node runner with production hardening:
    - Retry logic (MAX_RETRIES attempts)
    - Execution timing
    - Output guardrails
    - Memory storage
    - Trace tracking
    """
    task = _get_current_task(state)
    task_desc = task["description"] if task else state["user_input"]
    context = state.get("context", {})

    log_info(f"Node [{agent_type}]: Running on task: {task_desc[:80]}...")

    # Retry loop
    last_error = None
    for attempt in range(1, MAX_RETRIES + 2):  # 1 initial + MAX_RETRIES retries
        try:
            agent = _registry.get_agent(agent_type)

            # Build combined input with memory context
            memory_context = state.get("memory_context", "")
            combined_input = f"ORIGINAL GOAL: {state['user_input']}\n\nCURRENT TASK: {task_desc}"
            if memory_context:
                combined_input += f"\n\n{memory_context}"

            # Execute with timing
            with execution_timer(f"{agent_type}:{task['id'] if task else 'direct'}") as timer:
                output = agent.run(combined_input, context)

            result_text = output.get("result", str(output))
            duration = timer.duration_ms

            # Guardrail validation
            is_valid, message, output = validate_agent_output(agent_type, output)
            if not is_valid:
                log_warning(f"Node [{agent_type}]: Guardrail: {message}")
            result_text = output.get("result", result_text)

            # Store output in long-term memory
            try:
                memory = get_memory_manager()
                memory.store_agent_output(
                    agent_name=agent_type,
                    task_description=task_desc,
                    output=result_text,
                )
            except Exception as mem_err:
                log_error(f"Memory store failed (non-critical): {mem_err}")

            # Trace entry
            add_trace_entry(agent_type, "done", duration, task_desc[:100])

            log_info(f"Node [{agent_type}]: Completed in {duration:.0f}ms (attempt {attempt})")

            # Update context
            new_context = {**context, agent_type: result_text}

            # Mark task as done
            updated_plan = []
            for t in state.get("plan", []):
                if t["id"] == (task["id"] if task else ""):
                    updated_plan.append({
                        **t,
                        "status": "done",
                        "result": result_text,
                        "tool_calls": t.get("tool_calls", []),
                    })
                else:
                    updated_plan.append(t)

            return {
                "context": new_context,
                "plan": updated_plan,
            }

        except Exception as e:
            last_error = e
            if attempt <= MAX_RETRIES:
                log_warning(f"Node [{agent_type}]: Attempt {attempt} failed: {e}. Retrying...")
                add_trace_entry(agent_type, "retry", 0, str(e)[:100])
                time.sleep(1)  # Brief pause before retry
            else:
                log_error(f"Node [{agent_type}] failed after {attempt} attempts: {e}")
                add_trace_entry(agent_type, "failed", 0, str(e)[:100])

    # All retries exhausted — graceful degradation
    error_msg = f"Agent failed after {MAX_RETRIES + 1} attempts: {str(last_error)}"
    updated_plan = []
    for t in state.get("plan", []):
        if t["id"] == (task["id"] if task else ""):
            updated_plan.append({
                **t,
                "status": "failed",
                "result": error_msg,
                "tool_calls": [],
            })
        else:
            updated_plan.append(t)

    return {
        "context": {**context, agent_type: error_msg},
        "plan": updated_plan,
    }


# ============================================
# Individual Agent Nodes
# ============================================

def researcher_node(state: AgentState) -> dict:
    return _run_agent_node(state, "researcher")

def code_writer_node(state: AgentState) -> dict:
    return _run_agent_node(state, "code_writer")

def analysis_node(state: AgentState) -> dict:
    return _run_agent_node(state, "analysis")

def summarizer_node(state: AgentState) -> dict:
    return _run_agent_node(state, "summarizer")


# ============================================
# Memory Node
# ============================================

def memory_node(state: AgentState) -> dict:
    """Retrieves relevant past knowledge from ChromaDB."""
    user_input = state["user_input"]

    try:
        with execution_timer("memory_recall") as timer:
            memory = get_memory_manager()
            if memory.vector_store.count() > 0:
                recalled = memory.recall(user_input, top_k=3)
                if recalled:
                    add_trace_entry("memory", "done", timer.duration_ms, f"Recalled {len(recalled)} chars")
                    return {"memory_context": recalled}
        add_trace_entry("memory", "done", timer.duration_ms, "No relevant memory found")
    except Exception as e:
        log_error(f"[Memory Node] Error (non-critical): {e}")
        add_trace_entry("memory", "error", 0, str(e)[:100])

    return {"memory_context": ""}


# ============================================
# Router Node
# ============================================

def router_node(state: AgentState) -> dict:
    """Finds next pending task or aggregates final output."""
    plan = state.get("plan", [])

    # Budget check — prevent infinite loops
    completed = sum(1 for t in plan if t["status"] in ("done", "failed"))
    if not check_execution_budget(len(plan), completed):
        log_error("Router: Execution budget exceeded, forcing completion")
        return {
            "current_task_id": None,
            "final_output": "⚠️ Execution budget exceeded. Partial results available in the plan.",
        }

    # Find first pending task
    for task in plan:
        if task["status"] == "pending":
            log_info(f"Router: Next → {task['id']} ({task['agent']})")
            add_trace_entry("router", "routing", 0, f"→ {task['agent']}: {task['description'][:60]}")
            updated_plan = []
            for t in plan:
                if t["id"] == task["id"]:
                    updated_plan.append({**t, "status": "running"})
                else:
                    updated_plan.append(t)
            return {
                "current_task_id": task["id"],
                "plan": updated_plan,
            }

    # All tasks done
    log_info("Router: All tasks complete.")
    add_trace_entry("router", "done", 0, "All tasks complete")

    all_results = []
    for task in plan:
        result = task.get("result", "No result")
        status_icon = "✅" if task["status"] == "done" else "❌"
        all_results.append(
            f"## {status_icon} {task['agent'].replace('_', ' ').title()} — {task['description']}\n{result}"
        )

    return {
        "current_task_id": None,
        "final_output": "\n\n---\n\n".join(all_results),
    }


def route_to_agent(state: AgentState) -> str:
    """Conditional edge: routes to correct agent or 'done'."""
    task_id = state.get("current_task_id")
    if not task_id:
        return "done"

    for task in state.get("plan", []):
        if task["id"] == task_id:
            agent = task["agent"]
            valid_agents = {"researcher", "code_writer", "analysis", "summarizer"}
            if agent in valid_agents:
                return agent
            log_error(f"Router: Unknown agent '{agent}', defaulting to researcher")
            return "researcher"

    return "done"
