"""
analysis_agent.py
------------------
Agent responsible for deep analysis, logical reasoning, comparisons,
data interpretation, or multi-step evaluation tasks.

Now equipped with:
- 🧮 Calculator tool (safe math via SymPy)
- 🔍 Web Search tool (for fact-checking analysis)

The LLM can perform real calculations and verify claims.
"""

from typing import Dict, Any
from agents.base_agent import BaseAgent
from tools.calculator import calculator_tool
from tools.web_search import search_tool


class AnalysisAgent(BaseAgent):
    """
    Analysis Agent:
    - Performs deep reasoning with real calculations
    - Breaks down problems into steps
    - Can verify numerical claims with calculator
    - Can fact-check with web search
    """

    def __init__(self):
        super().__init__(
            name="analysis",
            role="Analyst",
            goal="Perform detailed reasoning, comparisons, and deep analysis. Use calculator for math and search for fact-checking.",
            temperature=0.3,
            tools=[calculator_tool, search_tool],  # 🧮 + 🔍
        )

    def run(self, user_input: str, context: Dict = None) -> Any:
        """Executes the analysis process with calculation and search."""
        context = context or {}
        formatted_context = self._format_context(context)

        prompt = f"""
USER REQUEST:
{user_input}

PREVIOUS CONTEXT:
{formatted_context}

INSTRUCTIONS:
- Break the solution down into **clear steps**.
- Use the calculator_tool for any math or numerical analysis.
- Use the search_tool to verify facts or get additional data if needed.
- Explain assumptions.
- Perform logical reasoning.
- Compare alternatives if relevant.
- Provide a well-structured final answer.

EXPECTED OUTPUT FORMAT:
- **Step-by-step reasoning**
- **Calculations** (show your work)
- **Summary conclusion**
- **Actionable recommendations (if any)**
"""

        result = self._call_llm(prompt)

        return {
            "agent": self.name,
            "role": self.role,
            "result": result,
        }
