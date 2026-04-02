# engine/agent_registry.py

"""
Agent Registry
---------------
Central registry to map agent type strings to agent classes.
Now uses get_llm() from config — no more hardcoded LLM settings.
"""

from agents.researcher_agent import ResearcherAgent
from agents.summarizer_agent import SummarizerAgent
from agents.code_writer_agent import CodeWriterAgent
from agents.analysis_agent import AnalysisAgent
from agents.custom_agent import CustomAgent


class AgentRegistry:
    """
    Central registry to load and fetch agents by name.
    Allows dynamic agent loading inside pipelines.
    """

    def __init__(self):
        self.registry = {
            "researcher": ResearcherAgent,
            "summarizer": SummarizerAgent,
            "code_writer": CodeWriterAgent,
            "analysis": AnalysisAgent,
            "custom": CustomAgent,
        }

    def get_agent(self, agent_type: str, instructions: str = None):
        """
        Returns an initialized agent based on agent_type.
        LLM provider is auto-configured from .env via get_llm().

        Args:
            agent_type: The type of agent to create (must be in registry)
            instructions: Optional instructions for custom agent

        Returns:
            An initialized agent instance
        """
        if agent_type not in self.registry:
            available = ", ".join(self.registry.keys())
            raise ValueError(
                f"Agent type '{agent_type}' is not registered. "
                f"Available: {available}"
            )

        AgentClass = self.registry[agent_type]

        # Special handling for custom agent
        if agent_type == "custom":
            return AgentClass(
                custom_role="Custom Role",
                custom_goal="Custom Goal",
                custom_instructions=instructions or "",
            )

        # All other agents — no config needed, they use get_llm() internally
        return AgentClass()

    def list_agents(self) -> list:
        """Returns list of available agent types."""
        return list(self.registry.keys())
