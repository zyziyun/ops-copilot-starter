import logging
import uuid  # noqa: F401
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse  # noqa: F401
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.agent.runtime import close_agent, get_agent  # noqa: F401
from app.config import settings
from app.db import engine, get_session
from app.rag.generate import generate
from app.rag.ingest import ingest_file
from app.rag.retrieve import retrieve

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.execute(text("SELECT 1"))  # fail fast if DB is down
    yield
    await close_agent()  # close the checkpointer pool
    await engine.dispose()  # return pooled connections


app = FastAPI(title="ops-copilot", lifespan=lifespan)

# the browser client is a different origin (:3000) than the API (:8000), so the
# cross-origin fetch needs CORS or it fails with "Failed to fetch"
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_methods=["*"],
    allow_headers=["*"],
)

# USD per 1M tokens (input, output) — for the live cost estimate in the UI
_PRICES = {"gpt-4o-mini": (0.15, 0.60), "gpt-4o": (2.50, 10.00)}


def _usage(inp: int, out: int, model: str) -> dict:
    pin, pout = _PRICES.get(model, (0.0, 0.0))
    return {
        "type": "usage",
        "model": model,
        "input_tokens": inp,
        "output_tokens": out,
        "total_tokens": inp + out,
        "cost_usd": round(inp / 1e6 * pin + out / 1e6 * pout, 6),
    }


class IngestReq(BaseModel):
    path: str


class QueryReq(BaseModel):
    question: str
    k: int = 5
    thread_id: str | None = None


class ResumeReq(BaseModel):
    thread_id: str
    decision: str = "approve"  # "approve" or "deny" (C4 in-browser HITL)


@app.get("/health")
async def health(session: AsyncSession = Depends(get_session)):
    await session.execute(text("SELECT 1"))
    return {"status": "ok"}


@app.post("/ingest")
async def ingest(req: IngestReq, session: AsyncSession = Depends(get_session)):
    n = await ingest_file(session, req.path)
    return {"ingested_chunks": n}


@app.post("/query")
async def query(req: QueryReq, session: AsyncSession = Depends(get_session)):
    chunks = await retrieve(session, req.question, k=req.k)
    if not chunks:
        return {"answer": "No documents ingested yet.", "sources": []}
    return await generate(req.question, chunks)


@app.post("/agent/stream")
async def agent_stream(req: QueryReq):
    # TODO (write together, C4): get_agent(); build cfg with a thread_id; define an
    # async event_gen() that `async for mode, data in agent.astream(..., cfg,
    # stream_mode=["updates","messages"])` emits JSON SSE events: "tool_call" and
    # "tool_result" from the "updates" mode (the trajectory) and "token" from the
    # "messages" mode (AIMessageChunk content). Accumulate chunk.usage_metadata
    # (input_tokens/output_tokens) and emit _usage(...) then {"type":"done"} at
    # the end. Return StreamingResponse(event_gen(), media_type="text/event-stream").
    raise NotImplementedError("C4: implement agent_stream")
