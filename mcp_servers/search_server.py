"""MCP server 2 — public web search via Tavily, over Streamable HTTP."""
import os

import httpx  # noqa: F401
from mcp.server.fastmcp import FastMCP

mcp = FastMCP(
    "ops-search",
    host=os.environ.get("MCP_HOST", "0.0.0.0"),
    port=int(os.environ.get("SEARCH_MCP_PORT", "8002")),
)


@mcp.tool()
async def web_search(query: str, max_results: int = 3) -> list[dict]:
    """Search the public web for the latest fix to an error or symptom."""
    # TODO (write together, C3): POST to https://api.tavily.com/search with
    # api_key from SEARCH_API_KEY, query, max_results, using an
    # httpx.AsyncClient(timeout=10). raise_for_status, then return
    # [{title, url, content}, ...] from the results.
    raise NotImplementedError("C3: implement web_search (MCP)")


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
