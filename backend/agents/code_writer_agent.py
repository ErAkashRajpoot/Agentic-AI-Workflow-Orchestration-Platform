"""
code_writer_agent.py
---------------------
Agent responsible for writing, improving, debugging, or analyzing code.

Now equipped with:
- 🖥️ Code Executor tool (sandboxed Python execution)

The LLM can write code AND execute it to verify correctness.
"""

from typing import Dict, Any
from agents.base_agent import BaseAgent
from tools.code_executor import code_executor_tool


class CodeWriterAgent(BaseAgent):
    """
    Code Writer Agent:
    - Writes new code in multiple languages
    - Can execute Python code to verify it works
    - Improves or optimizes existing code
    - Fixes bugs with verification
    """

    def __init__(self):
        super().__init__(
            name="code_writer",
            role="Software Developer",
            goal="Write, debug, optimize, and explain code. Execute Python code to verify it works.",
            temperature=0.2,
            tools=[code_executor_tool],  # 🖥️ Code execution attached
        )

    def run(self, user_input: str, context: Dict = None) -> Any:
        """Executes the code writing process with execution capability."""
        context = context or {}
        formatted_context = self._format_context(context)

        prompt = f"""
USER REQUEST:
{user_input}

PREVIOUS CONTEXT:
{formatted_context}

TASKS:
- If the user wants new code: write clean, optimized, production-ready code.
- If debugging: fix the issues and explain the fix.
- If optimizing: rewrite with better structure, speed, or readability.
- After writing Python code, use the code_executor_tool to test it and verify it works.

IMPORTANT:
- When writing Python code, use the code_executor_tool to run a quick test to confirm it works.
- If execution fails, fix the code and try again.

RETURN FORMAT:
Use markdown with:
- **Code Blocks** (with language tags)
- **Execution Results** (if tested)
- **Explanations**
"""

        result = self._call_llm(prompt)

        return {
            "agent": self.name,
            "role": self.role,
            "result": result,
        }
