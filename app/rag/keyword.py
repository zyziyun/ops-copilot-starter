from sqlalchemy import func, select  # noqa: F401
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Chunk


async def keyword_search(
    session: AsyncSession, query: str, k: int = 20
) -> list[Chunk]:
    # TODO (write together, C2): build a tsquery with func.plainto_tsquery(
    # "english", query), filter rows where Chunk.content_tsv @@ tsq (use
    # .op("@@")), order by func.ts_rank(...).desc(), limit k, return the rows.
    raise NotImplementedError("C2: implement keyword_search")
