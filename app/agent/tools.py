"""Ops tools, in two layers.

1. Plain async functions that take an ``AsyncSession`` — the real logic and what
   the unit tests exercise. These are the C3 "write together" bodies.
2. LangChain ``@tool`` wrappers (starter provided) that open their own session
   and expose only the business arguments. ToolNode runs these.

``WRITE_TOOLS`` is the single source of truth for "this needs approval".
"""
import os  # noqa: F401

import httpx  # noqa: F401
from langchain_core.tools import tool
from sqlalchemy import text  # noqa: F401
from sqlalchemy.ext.asyncio import AsyncSession
from tenacity import retry, stop_after_attempt, wait_exponential  # noqa: F401

from app.db import SessionLocal
from app.rag.hybrid import hybrid_search  # noqa: F401


# --- internal RAG tool ---
async def search_runbooks(session: AsyncSession, query: str) -> str:
    """Search internal runbooks and docs for how to handle an ops symptom."""
    # TODO (write together, C3): hybrid_search(session, query, k=4). If empty,
    # return "NO_INTERNAL_RESULTS" (signals the agent to try web search);
    # otherwise join "[source] content[:400]" over the chunks.
    raise NotImplementedError("C3: implement search_runbooks")


# --- read-only ops tools (safe, auto-execute) ---
async def get_db_connections(session: AsyncSession) -> str:
    """Return current connection count and the max allowed."""
    # TODO (write together, C3): SELECT count(*) AS used and
    # current_setting('max_connections')::int AS max FROM pg_stat_activity;
    # return f"connections: {used}/{max}".
    raise NotImplementedError("C3: implement get_db_connections")


async def get_slow_queries(session: AsyncSession) -> str:
    """Return currently active queries running longer than 5 seconds."""
    # TODO (write together, C3): SELECT pid, now()-query_start AS dur, left(query,80)
    # FROM pg_stat_activity WHERE state='active' AND now()-query_start >
    # interval '5 seconds' ORDER BY dur DESC LIMIT 5; format rows or "none".
    raise NotImplementedError("C3: implement get_slow_queries")


# more read-only inspectors slot in the same way (provided as worked examples)
async def get_table_sizes(session: AsyncSession) -> str:
    """Return the largest tables by total on-disk size."""
    rows = (await session.execute(text(
        "SELECT relname, pg_size_pretty(pg_total_relation_size(relid)) AS size "
        "FROM pg_catalog.pg_statio_user_tables "
        "ORDER BY pg_total_relation_size(relid) DESC LIMIT 5"
    ))).all()
    return "\n".join(f"{r.relname}: {r.size}" for r in rows) or "no user tables"


async def get_locks(session: AsyncSession) -> str:
    """Return current relation-level locks (useful for spotting blocking)."""
    rows = (await session.execute(text(
        "SELECT pid, mode, relation::regclass AS rel, granted "
        "FROM pg_locks WHERE relation IS NOT NULL ORDER BY granted, pid LIMIT 10"
    ))).all()
    return "\n".join(
        f"pid={r.pid} {r.mode} on {r.rel} granted={r.granted}" for r in rows
    ) or "no locks"


# --- write tools (require approval) ---
WRITE_TOOLS = {"terminate_query", "create_ticket", "restart_service"}


async def terminate_query(session: AsyncSession, pid: int) -> str:
    """Terminate a stuck backend query by pid. WRITE ACTION."""
    # TODO (write together, C3): SELECT pg_terminate_backend(:pid); commit;
    # return f"terminated pid {pid}".
    raise NotImplementedError("C3: implement terminate_query")


async def create_ticket(session: AsyncSession, title: str, severity: str) -> str:
    """File an incident ticket. WRITE ACTION."""
    # TODO (write together, C3): INSERT INTO tickets(title, severity, created_at)
    # VALUES (:t, :s, now()) RETURNING id; commit; return f"created ticket #{id}".
    raise NotImplementedError("C3: implement create_ticket")


async def restart_service(session: AsyncSession, service: str) -> str:
    """Request a restart of an ops service. WRITE ACTION (simulated)."""
    # TODO (write together, C3): no real orchestrator — return a confirmation
    # string. The point is that it is a *write* and goes through the gate.
    raise NotImplementedError("C3: implement restart_service")


# --- web search, with a tenacity reliability wrapper (C3 Step 6) ---
async def _tavily_search(query: str, max_results: int = 3) -> list[dict]:
    # TODO (write together, C3): wrap with @retry(stop=stop_after_attempt(3),
    # wait=wait_exponential(multiplier=1, max=8)); POST to https://api.tavily.com/
    # search with api_key from SEARCH_API_KEY, query, max_results, 10s timeout;
    # raise_for_status; return [{title,url,content}, ...].
    raise NotImplementedError("C3: implement _tavily_search")


# ---------------------------------------------------------------------------
# LangChain tool wrappers (starter provided) — each opens its own session.
# ---------------------------------------------------------------------------
@tool("search_runbooks")
async def search_runbooks_tool(query: str) -> str:
    """Search internal runbooks and docs for how to handle an ops symptom."""
    async with SessionLocal() as s:
        return await search_runbooks(s, query)


@tool("get_db_connections")
async def get_db_connections_tool() -> str:
    """Return the current Postgres connection count and the max allowed."""
    async with SessionLocal() as s:
        return await get_db_connections(s)


@tool("get_slow_queries")
async def get_slow_queries_tool() -> str:
    """Return active queries running longer than 5 seconds."""
    async with SessionLocal() as s:
        return await get_slow_queries(s)


@tool("get_table_sizes")
async def get_table_sizes_tool() -> str:
    """Return the largest tables by total on-disk size."""
    async with SessionLocal() as s:
        return await get_table_sizes(s)


@tool("get_locks")
async def get_locks_tool() -> str:
    """Return current relation-level locks (spot blocking)."""
    async with SessionLocal() as s:
        return await get_locks(s)


@tool("terminate_query")
async def terminate_query_tool(pid: int) -> str:
    """Terminate a stuck backend query by pid. WRITE ACTION (needs approval)."""
    async with SessionLocal() as s:
        return await terminate_query(s, pid)


@tool("create_ticket")
async def create_ticket_tool(title: str, severity: str) -> str:
    """File an incident ticket. WRITE ACTION (needs approval)."""
    async with SessionLocal() as s:
        return await create_ticket(s, title, severity)


@tool("restart_service")
async def restart_service_tool(service: str) -> str:
    """Request a restart of an ops service. WRITE ACTION (needs approval)."""
    async with SessionLocal() as s:
        return await restart_service(s, service)


@tool("web_search")
async def web_search_tool(query: str) -> str:
    """Search the public web for the latest fix to an error or symptom.

    Use this only when ``search_runbooks`` returns NO_INTERNAL_RESULTS.
    """
    try:
        results = await _tavily_search(query)
    except NotImplementedError:
        raise
    except Exception:
        return "WEB_SEARCH_UNAVAILABLE: I could not reach the web; rely on runbooks."
    return "\n\n".join(
        f"[{r['title']}] {r['content']}" for r in results
    ) or "NO_WEB_RESULTS"


TOOLS = [
    search_runbooks_tool,
    get_db_connections_tool,
    get_slow_queries_tool,
    get_table_sizes_tool,
    get_locks_tool,
    terminate_query_tool,
    create_ticket_tool,
    restart_service_tool,
    web_search_tool,
]
