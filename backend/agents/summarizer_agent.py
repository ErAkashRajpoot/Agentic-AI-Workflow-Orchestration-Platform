"""
summarizer_agent.py
--------------------
Agent responsible for summarizing text, reducing verbosity,
and producing concise structured summaries.

Uses LangChain for LLM calls via BaseAgent.
"""

from typing import Dict, Any
from agents.base_agent import BaseAgent


class SummarizerAgent(BaseAgent):
    """
    Summarizer agent:
    - Reads large text chunks
    - Summarizes them concisely
    - Produces multi-level summaries
    """

    def __init__(self):
        super().__init__(
            name="summarizer",
            role="Summarization Expert",
            goal="Convert large text into concise, accurate summaries.",
            temperature=0.2,
        )

    def run(self, user_input: str, context: Dict = None) -> Any:
        """Executes the summarization process."""
        context = context or {}
        formatted_context = self._format_context(context)

        prompt = f"""
INPUT TEXT:
{user_input}

PREVIOUS CONTEXT:
{formatted_context}

TASK:
1. Summarize the above text and any relevant context.
2. Keep the summary factual and concise.
3. Provide 3 levels:
   - **Key Summary** (2–3 lines)
   - **Detailed Summary** (5–7 bullet points)
   - **Important Takeaways** (3 points)

FORMAT:
Return a markdown structured output.
"""

        result = self._call_llm(prompt)

        return {
            "agent": self.name,
            "role": self.role,
            "result": result,
        }
