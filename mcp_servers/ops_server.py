"""MCP server 1 — internal ops tools, over Streamable HTTP.

FastMCP turns each ``@mcp.tool()`` function into a tool: function name -> tool
name, type hints -> input schema, docstring -> description.
"""
import os

from mcp.server.fastmcp import FastMCP

from app.agent.tools import (  # noqa: F401
    get_db_connections,
    get_locks,
    get_slow_queries,
    get_table_sizes,
    search_runbooks,
)
from app.db import SessionLocal

# distinct port from the API (8000) and the search server (8002); host/port go
# on the constructor, not on run()
mcp = FastMCP(
    "ops-internal",
    host=os.environ.get("MCP_HOST", "0.0.0.0"),
    port=int(os.environ.get("OPS_MCP_PORT", "8001")),
)


@mcp.tool()
async def search_runbooks_tool(query: str) -> str:
    """Search internal runbooks and docs for an ops symptom."""
    # TODO (write together, C3): open a SessionLocal() and call the C3
    # search_runbooks(session, query).
    raise NotImplementedError("C3: implement search_runbooks_tool (MCP)")


@mcp.tool()
async def db_connections() -> str:
    """Current Postgres connection count vs max."""
    # TODO (write together, C3): open a SessionLocal() and call
    # get_db_connections(session).
    raise NotImplementedError("C3: implement db_connections (MCP)")


@mcp.tool()
async def slow_queries() -> str:
    """Active queries running longer than 5 seconds."""
    # TODO (write together, C3): open a SessionLocal() and call
    # get_slow_queries(session).
    raise NotImplementedError("C3: implement slow_queries (MCP)")


# provided worked examples (same shape as the three above)
@mcp.tool()
async def table_sizes() -> str:
    """Largest tables by total on-disk size."""
    async with SessionLocal() as session:
        return await get_table_sizes(session)


@mcp.tool()
async def locks() -> str:
    """Current relation-level locks (spot blocking)."""
    async with SessionLocal() as session:
        return await get_locks(session)


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
