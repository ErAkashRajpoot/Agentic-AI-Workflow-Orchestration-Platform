"""
custom_agent.py
----------------
A flexible agent that adapts its behavior dynamically based on
user-defined instructions. Used when users create custom agents
on the frontend.

Uses LangChain for LLM calls via BaseAgent.
"""

from typing import Dict, Any
from agents.base_agent import BaseAgent


class CustomAgent(BaseAgent):
    """
    Custom Agent:
    - Generates responses based on user-defined instructions.
    - Takes dynamic behavior, goals, roles, or constraints from the flow.
    - Perfect for user-created agents in the drag-and-drop UI.
    """

    def __init__(self, custom_role: str = "Custom Role",
                 custom_goal: str = "Custom Goal",
                 custom_instructions: str = ""):
        super().__init__(
            name="custom_agent",
            role=custom_role,
            goal=custom_goal,
            temperature=0.3,
        )
        self.custom_instructions = custom_instructions

    def run(self, user_input: str, context: Dict = None) -> Any:
        """Executes with custom instructions."""
        context = context or {}
        formatted_context = self._format_context(context)

        prompt = f"""
ROLE:
{self.role}

GOAL:
{self.goal}

ADDITIONAL INSTRUCTIONS:
{self.custom_instructions}

USER INPUT:
{user_input}

CONTEXT FROM PREVIOUS AGENTS:
{formatted_context}

OUTPUT INSTRUCTIONS:
- Follow the custom instructions strictly.
- Be accurate, concise, and structured.
- Produce helpful, high-quality output.
"""

        result = self._call_llm(prompt)

        return {
            "agent": self.name,
            "role": self.role,
            "goal": self.goal,
            "instructions": self.custom_instructions,
            "result": result,
        }
