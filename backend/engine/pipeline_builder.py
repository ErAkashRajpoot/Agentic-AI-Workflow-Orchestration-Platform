# engine/pipeline_builder.py

from engine.agent_registry import AgentRegistry
from utils.logger import log_info, log_error


class PipelineBuilder:
    """
    Builds an execution pipeline based on user requested agents and flow.
    The pipeline is simply an ordered list of agent execution steps.
    """

    def __init__(self):
        self.agent_registry = AgentRegistry()

    def build_pipeline(self, steps: list):
        """
        steps: List of dictionaries
        Example:
        [
            {"agent": "researcher", "instructions": "Find info on AI"},
            {"agent": "summarizer"},
            {"agent": "code_writer", "instructions": "Generate React component"},
        ]
        """
        pipeline = []
        try:
            for step in steps:
                agent_type = step.get("agent")
                instructions = step.get("instructions")

                agent_instance = self.agent_registry.get_agent(
                    agent_type=agent_type,
                    instructions=instructions
                )

                pipeline.append(agent_instance)

            log_info(f"Pipeline constructed with {len(pipeline)} agents.")
            return pipeline

        except Exception as e:
            log_error(f"Pipeline build failed: {e}")
            raise e


def build_pipeline(payload: dict):
    """
    Convenience function to build a pipeline from a payload.
    
    Args:
        payload: Dictionary with 'agents' key containing agent configurations
    
    Returns:
        List of agent instances ready for execution
    """
    builder = PipelineBuilder()
    steps = payload.get("agents", [])
    return builder.build_pipeline(steps)
