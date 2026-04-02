"""
researcher_agent.py
--------------------
Agent specialized in gathering information using web search.

Now equipped with:
- 🔍 Web Search tool (DuckDuckGo — free, real internet results)

The LLM decides when to search based on the query.
"""

from typing import Dict, Any
from agents.base_agent import BaseAgent
from tools.web_search import search_tool


class ResearcherAgent(BaseAgent):
    """
    Researcher agent:
    - Performs real web searches via DuckDuckGo
    - Extracts facts and key insights
    - Produces structured bullet-point analysis
    """

    def __init__(self):
        super().__init__(
            name="researcher",
            role="Research Expert",
            goal="Gather detailed information using web search, analyze content, and produce structured insights.",
            temperature=0.3,
            tools=[search_tool],  # 🔍 Web search attached
        )

    def run(self, user_input: str, context: Dict = None) -> Any:
        """Executes the research process with web search capability."""
        context = context or {}
        formatted_context = self._format_context(context)

        prompt = f"""
USER REQUEST:
{user_input}

PREVIOUS CONTEXT:
{formatted_context}

TASK:
1. Use the search tool to find real, current information about the topic.
2. Analyze the search results and extract key facts.
3. Provide detailed and structured analysis with sources.

IMPORTANT:
- ALWAYS use the search_tool to look up real information. Do NOT make up facts.
- Cite your sources.

FORMAT:
- Use clear bullet points
- Be factual and specific
- Include sources/links where available
"""

        result = self._call_llm(prompt)

        return {
            "agent": self.name,
            "role": self.role,
            "result": result,
        }
