# tools/search.py

from pydantic_ai.common_tools.duckduckgo import duckduckgo_search_tool

# Ready-to-use DuckDuckGo tool - pass into any agent that needs web search
web_search_tool = duckduckgo_search_tool()