import logging
from pathlib import Path

from sqlalchemy import delete  # noqa: F401  (used once ingest_file is built)
from sqlalchemy.ext.asyncio import AsyncSession

from app.clients import embed_texts  # noqa: F401
from app.models import Chunk  # noqa: F401

log = logging.getLogger(__name__)

TEXT_SUFFIXES = {".md", ".markdown", ".txt", ""}


def load_text(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")


def parse_front_matter(text: str) -> tuple[str, dict]:
    """Split optional ``--- ... ---`` front-matter off the top.

    ``source_system`` becomes its own column; any other keys (title, severity,
    doc_type, url, …) become the chunk's structured ``doc_metadata`` (C2+).
    """
    meta: dict[str, str] = {}
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            block = text[3:end].strip()
            for line in block.splitlines():
                if ":" in line:
                    k, _, v = line.partition(":")
                    meta[k.strip()] = v.strip()
            text = text[end + 4 :].lstrip("\n")
    return text, meta


def chunk_text(text: str, size: int = 1000, overlap: int = 150) -> list[str]:
    # TODO (write together, C1): normalize whitespace, then slide a window of
    # `size` chars across the text advancing by `size - overlap` each step, and
    # drop empty chunks. Return the list of chunk strings.
    raise NotImplementedError("C1: implement chunk_text")


async def ingest_file(session: AsyncSession, path: str) -> int:
    # TODO (write together, C1): for text/markdown read + parse_front_matter
    # (pop source_system; the rest is doc_metadata). Build typed units with
    # `from app.rag.multimodal import build_units` (text chunks + tables + pdf +
    # image captions), embed every unit's content, then in ONE transaction delete
    # prior chunks for this source and add_all new Chunk rows (source, chunk_index,
    # content, embedding, source_system, doc_metadata, modality). Commit; return
    # the unit count. The delete-then-insert is what makes re-ingest idempotent.
    raise NotImplementedError("C1: implement ingest_file")
