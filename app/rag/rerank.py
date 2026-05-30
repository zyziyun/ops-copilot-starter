import json  # noqa: F401

from app.clients import aclient  # noqa: F401
from app.config import settings  # noqa: F401
from app.models import Chunk


async def llm_rerank(query: str, chunks: list[Chunk], top_n: int = 5) -> list[Chunk]:
    # TODO (write together, C2): list the candidates as "[i] content[:300]", ask
    # the chat model (temperature 0) to return ONLY a JSON array of the top_n best
    # indices, parse it (strip backticks; fall back to pre-rerank order on parse
    # failure), and return chunks reordered by those indices, capped at top_n.
    raise NotImplementedError("C2: implement llm_rerank")
