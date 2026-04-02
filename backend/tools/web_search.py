"""
web_search.py
--------------
Web search tool using DuckDuckGo (free, no API key required).

Can be used as:
1. A standalone function: search_web("query")
2. A LangChain tool: search_tool (for agent bind_tools)
"""

from langchain_core.tools import tool
from utils.logger import log_info, log_error


def search_web(query: str, num_results: int = 5) -> str:
    """
    Search the web using DuckDuckGo and return formatted results.
    Free, no API key needed.
    """
    try:
        from duckduckgo_search import DDGS

        log_info(f"[Search Tool] Searching: {query}")

        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=num_results))

        if not results:
            return f"No search results found for: {query}"

        formatted = []
        for i, r in enumerate(results, 1):
            title = r.get("title", "No title")
            body = r.get("body", "No description")
            href = r.get("href", "")
            formatted.append(f"{i}. **{title}**\n   {body}\n   Source: {href}")

        output = f"### Search Results for: \"{query}\"\n\n" + "\n\n".join(formatted)
        log_info(f"[Search Tool] Found {len(results)} results")
        return output

    except ImportError:
        return "[Search Error] duckduckgo-search not installed. Run: pip install duckduckgo-search"
    except Exception as e:
        log_error(f"[Search Tool] Error: {e}")
        return f"[Search Error] {str(e)}"


@tool
def search_tool(query: str) -> str:
    """Search the web for real-time information using DuckDuckGo. Use this when you need current facts, recent news, or information that may not be in your training data. Input should be a search query string."""
    return search_web(query)
