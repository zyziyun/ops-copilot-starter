"""Durable agent runtime backed by the same Postgres as the data layer."""
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver  # noqa: F401
from psycopg_pool import AsyncConnectionPool

from app.agent.graph import build_graph  # noqa: F401
from app.config import settings

# psycopg-style URL for the checkpointer (plain postgresql://, no +asyncpg)
CKPT_URL = settings.checkpoint_url

_CONNECTION_KWARGS = {"autocommit": True, "prepare_threshold": 0}

_pool: AsyncConnectionPool | None = None
_agent = None


async def get_agent():
    # TODO (write together, C3): on first call, open one persistent
    # AsyncConnectionPool(conninfo=CKPT_URL, kwargs=_CONNECTION_KWARGS) with
    # `await pool.open(wait=True, timeout=10)` (wait=True so saver.setup() does
    # not hang on psycopg-pool 3.3+), build an AsyncPostgresSaver(pool), await
    # saver.setup() once, and cache build_graph(saver) as a module-global
    # singleton. Return the cached agent.
    # NOTE: do NOT use AsyncPostgresSaver.from_conn_string(...).setup() — that is
    # a context manager and would close the connection immediately.
    raise NotImplementedError("C3: implement get_agent")


async def close_agent() -> None:
    global _pool, _agent
    if _pool is not None:
        await _pool.close()
    _pool = None
    _agent = None
