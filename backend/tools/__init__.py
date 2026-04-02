"""
tools package — External tool integrations for agents.

Available tools:
- web_search: DuckDuckGo search (free, no API key)
- calculator: Safe math evaluation (sympy)
- code_executor: Sandboxed Python execution (subprocess + timeout)
"""

from tools.web_search import search_web, search_tool
from tools.calculator import calculate, calculator_tool
from tools.code_executor import execute_code, code_executor_tool

ALL_TOOLS = [search_tool, calculator_tool, code_executor_tool]
