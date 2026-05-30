import argparse
import asyncio
import json  # noqa: F401  (used by the evaluate loop you build in C2)
import sys
from collections import defaultdict
from pathlib import Path

from app.clients import aclient
from app.config import settings
from app.db import SessionLocal  # noqa: F401
from app.rag.generate import generate  # noqa: F401
from app.rag.hybrid import hybrid_search  # noqa: F401
from app.rag.retrieve import retrieve  # noqa: F401  C1 dense-only baseline

GOLDEN = Path(__file__).parent / "golden.jsonl"
FAITHFULNESS_FLOOR = 0.8

JUDGE = (
    "You are grading an answer for faithfulness to its sources. "
    "Return ONLY a float 0.0-1.0: 1.0 if every claim is supported by the "
    "sources, 0.0 if the answer contradicts or invents facts."
)


async def judge_faithfulness(answer: str, context: str) -> float:
    resp = await aclient.chat.completions.create(
        model=settings.chat_model,
        temperature=0,
        messages=[
            {
                "role": "user",
                "content": f"{JUDGE}\n\nSOURCES:\n{context}\n\nANSWER:\n{answer}",
            }
        ],
    )
    try:
        return float(resp.choices[0].message.content.strip())
    except ValueError:
        return 0.0


async def evaluate(retriever_name: str) -> dict:
    # TODO (write together, C2): load eval/golden.jsonl. For each row, retrieve
    # with dense `retrieve` or `hybrid_search` (passing row.get("scope") as
    # source_system for far_leak rows). Count a retrieval hit if any expected
    # source (string or list) appears in a chunk's source_system. Generate an
    # answer and score it with judge_faithfulness. Return retriever name,
    # retrieval_hit_rate, avg_faithfulness, and a hit_rate_by_type breakdown.
    _ = defaultdict  # used by the per-type breakdown once built
    raise NotImplementedError("C2: implement the evaluate loop")


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--gate",
        action="store_true",
        help=f"exit non-zero if avg_faithfulness < {FAITHFULNESS_FLOOR}",
    )
    args = parser.parse_args()

    results = []
    for name in ("dense", "hybrid"):
        res = await evaluate(name)
        print(res)
        results.append(res)

    if args.gate:
        hybrid = next(r for r in results if r["retriever"] == "hybrid")
        if hybrid["avg_faithfulness"] < FAITHFULNESS_FLOOR:
            print(
                f"GATE FAILED: hybrid avg_faithfulness "
                f"{hybrid['avg_faithfulness']} < {FAITHFULNESS_FLOOR}",
                file=sys.stderr,
            )
            sys.exit(1)
        print(f"GATE PASSED: faithfulness >= {FAITHFULNESS_FLOOR}")


if __name__ == "__main__":
    asyncio.run(main())
