"""
flow_executor.py
-----------------
Executes an ordered list of agents as a sequential pipeline.
This is the BACKWARD-COMPATIBLE executor — kept for /api/run_flow.

For the new LangGraph-based orchestrator, see engine/orchestrator.py.
"""

from typing import List, Dict, Any
from utils.logger import log_info, log_error


class FlowExecutor:
    """
    Flow Executor:
    - Runs each agent in sequence
    - Passes context from one agent to the next
    - Collects and returns results
    """

    def __init__(self, agents: List[Any], execution_mode: str = "sequential"):
        self.agents = agents
        self.execution_mode = execution_mode

    def execute(self, user_input: str) -> Dict:
        """Executes the agent pipeline sequentially."""
        if self.execution_mode not in ["sequential"]:
            raise ValueError("Only sequential mode is supported in legacy executor.")

        context = {}
        results = []

        for agent in self.agents:
            try:
                log_info(f"Running agent: {agent.name} ({agent.role})")
                output = agent.run(user_input, context)

                # Save output for next agent as context
                context[agent.name] = output

                # Add to results list
                results.append({
                    "agent": agent.name,
                    "role": agent.role,
                    "goal": agent.goal,
                    "output": output,
                })
                log_info(f"Agent {agent.name} completed successfully")

            except Exception as e:
                log_error(f"Agent {agent.name} failed: {e}")
                results.append({
                    "agent": agent.name,
                    "role": agent.role,
                    "goal": agent.goal,
                    "output": {"agent": agent.name, "role": agent.role, "result": f"ERROR: {str(e)}"},
                })

        return {
            "execution_mode": self.execution_mode,
            "total_agents": len(self.agents),
            "results": results,
            "final_output": results[-1]["output"] if results else None,
        }


def execute_flow(pipeline: List[Any], user_input: str = "", execution_mode: str = "sequential") -> Dict:
    """
    Convenience function to execute a pipeline of agents.
    Used by /api/run_flow (backward compat).
    """
    try:
        executor = FlowExecutor(agents=pipeline, execution_mode=execution_mode)
        result = executor.execute(user_input)
        log_info(f"Flow executed successfully with {len(pipeline)} agents")
        return result
    except Exception as e:
        log_error(f"Flow execution failed: {e}")
        raise e
