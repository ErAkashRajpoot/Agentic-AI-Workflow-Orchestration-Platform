"""
base_agent.py
--------------
Base class for all agents in the system.
Now powered by LangChain with tool support.

Agents can:
- Call LLMs via any provider (Groq/OpenAI/Ollama)
- Use tools (search, calculator, code execution)
- Access memory for relevant past knowledge
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage

from config.llm_config import get_llm


class BaseAgent(ABC):
    """
    Abstract base class for all agents.
    Uses LangChain for LLM calls — provider is determined by .env config.
    Supports tool calling when tools are attached.
    """

    def __init__(self, name: str, role: str, goal: str,
                 temperature: float = 0.3, tools: List = None):
        self.name = name
        self.role = role
        self.goal = goal
        self.tools = tools or []
        self.llm = get_llm(temperature=temperature)

        # If tools are provided, bind them to the LLM
        if self.tools:
            self.llm_with_tools = self.llm.bind_tools(self.tools)
        else:
            self.llm_with_tools = None

    @abstractmethod
    def run(self, user_input: str, context: Dict = None) -> Any:
        """
        Main execution function for each agent.
        Must return a dict with at least: {"agent", "role", "result"}
        """
        pass

    def _call_llm(self, prompt: str) -> str:
        """
        Calls the LLM using LangChain.
        If tools are available, handles tool calling loop.
        """
        if self.llm_with_tools and self.tools:
            return self._call_llm_with_tools(prompt)

        # Simple LLM call (no tools)
        messages = ChatPromptTemplate.from_messages([
            ("system", f"You are a {self.role}. Your goal: {self.goal}"),
            ("human", "{input}"),
        ])
        chain = messages | self.llm | StrOutputParser()
        return chain.invoke({"input": prompt})

    def _call_llm_with_tools(self, prompt: str, max_iterations: int = 5) -> str:
        """
        ReAct-style tool calling loop:
        1. Send prompt to LLM with tool descriptions
        2. If LLM requests a tool call → execute tool → feed result back
        3. Repeat until LLM gives a final text answer (or max iterations)
        """
        messages = [
            SystemMessage(content=(
                f"You are a {self.role}. Your goal: {self.goal}\n\n"
                f"You have access to the following tools. Use them when needed "
                f"to gather real information or perform computations. "
                f"You can call multiple tools if needed."
            )),
            HumanMessage(content=prompt),
        ]

        tool_map = {t.name: t for t in self.tools}

        for iteration in range(max_iterations):
            response = self.llm_with_tools.invoke(messages)

            # Check if LLM wants to call tools
            if hasattr(response, 'tool_calls') and response.tool_calls:
                # Add the AI message (with tool call requests)
                messages.append(response)

                # Execute each tool call
                for tool_call in response.tool_calls:
                    tool_name = tool_call["name"]
                    tool_args = tool_call["args"]

                    if tool_name in tool_map:
                        # Execute the tool
                        tool_result = tool_map[tool_name].invoke(tool_args)
                        messages.append(ToolMessage(
                            content=str(tool_result),
                            tool_call_id=tool_call["id"],
                        ))
                    else:
                        messages.append(ToolMessage(
                            content=f"Tool '{tool_name}' not found.",
                            tool_call_id=tool_call["id"],
                        ))
            else:
                # LLM gave a final text response (no tool calls)
                return response.content

        # Fallback: return last response content
        return response.content if hasattr(response, 'content') else str(response)

    def _format_context(self, context: Dict) -> str:
        """
        Format context dict into readable text for LLM consumption.
        Replaces the old str(dict) approach with structured markdown.
        """
        if not context:
            return "No previous context available."

        parts = []
        for agent_name, output in context.items():
            if isinstance(output, dict):
                result = output.get("result", str(output))
            else:
                result = str(output)
            # Truncate very long results
            if len(result) > 2000:
                result = result[:2000] + "\n... (truncated)"
            parts.append(f"### {agent_name.replace('_', ' ').title()}\n{result}")

        return "\n\n".join(parts)

    def __repr__(self):
        tools_str = f", tools=[{', '.join(t.name for t in self.tools)}]" if self.tools else ""
        return f"<{self.__class__.__name__} name='{self.name}'{tools_str}>"
