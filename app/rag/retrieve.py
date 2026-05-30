from sqlalchemy import select  # noqa: F401
from sqlalchemy.ext.asyncio import AsyncSession

from app.clients import embed_texts  # noqa: F401
from app.models import Chunk


async def retrieve(session: AsyncSession, question: str, k: int = 5) -> list[Chunk]:
    # TODO (write together, C1): embed the question once, then SELECT the k
    # nearest chunks ordered by Chunk.embedding.cosine_distance(q_emb). Return
    # the list of Chunk rows. This is pgvector ANN retrieval as plain SQL.
    raise NotImplementedError("C1: implement retrieve")
