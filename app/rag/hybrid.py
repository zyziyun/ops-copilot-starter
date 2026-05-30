import asyncio  # noqa: F401

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.clients import embed_texts  # noqa: F401
from app.models import Chunk
from app.rag.fusion import rrf_merge  # noqa: F401
from app.rag.keyword import keyword_search  # noqa: F401
from app.rag.rerank import llm_rerank  # noqa: F401


async def _vector_search(session, q_emb, k, source_system=None):
    stmt = select(Chunk).order_by(Chunk.embedding.cosine_distance(q_emb)).limit(k)
    if source_system:
        stmt = stmt.where(Chunk.source_system == source_system)
    res = await session.execute(stmt)
    return list(res.scalars().all())


async def hybrid_search(
    session: AsyncSession,
    query: str,
    k: int = 5,
    fetch_k: int = 20,
    source_system: str | None = None,
    rerank: bool = False,
) -> list[Chunk]:
    # TODO (write together, C2): embed the query once, then run _vector_search
    # and keyword_search concurrently with asyncio.gather (return_exceptions so a
    # failed arm degrades to []), merge with rrf_merge, apply the optional
    # source_system filter on the vector arm, and optionally llm_rerank down to k.
    raise NotImplementedError("C2: implement hybrid_search")
