# Course branch scheme — Ops Copilot starter

This is the **starter** repo. Every `✍️ write together` block from the handouts
(C1–C4) is replaced by a clearly marked `# TODO (write together, CN): ...` stub
that raises `NotImplementedError`. Everything else (config, db, models,
migrations, the tool wrappers, the MCP scaffolding, the test harness, imports) is
already in place and working. You fill in the stubs chapter by chapter to
reconstruct the complete app.

## The stubs, by chapter

| Chapter | You implement |
|---|---|
| C1 | `chunk_text`, `ingest_file`, dense `retrieve` |
| C2 | `keyword_search`, `rrf_merge`, `hybrid_search`, `llm_rerank`, the `evaluate` loop, + 3 more `golden.jsonl` rows |
| C3 | the `tools.py` read/write tool bodies + `_tavily_search`, `should_continue`/`approval_node`/`route_after_approval`/`build_graph`, `get_agent`, the two MCP `@mcp.tool` bodies, and `app/agent/tests/test_hitl.py` |
| C4 | the `agent_stream` SSE route, the Next.js streaming reader loop, and the CI `eval --gate` + `needs: test` lines |

## Test layout

Unit tests are co-located with the code they exercise; the one true end-to-end
test sits apart:

```
app/agent/tests/   test_tools.py test_hitl.py test_durable.py test_injection.py
app/rag/tests/     test_fusion.py test_keyword.py
tests/e2e/         test_retrieval.py   (full DB + OpenAI eval)
app/testing.py     scripted fake model + skip markers (shared)
app/conftest.py    the memory_checkpointer fixture
conftest.py        global env + NullPool engine for tests
```

## Advanced RAG extras (provided, not stubbed)

Beyond the core write-together flow, the repo ships a working **advanced RAG**
layer you can read and use any time: structured JSONB `doc_metadata` + filtered
retrieval (`app/rag/advanced.py`), HyDE + query rewriting (`app/rag/rewrite.py`),
and multimodal ingest — PDF text, markdown tables, image captioning
(`app/rag/multimodal.py`). Their tests (`app/rag/tests/test_multimodal.py`,
`test_advanced.py`) are provided, so they pass from `c1-start` (the deterministic
ones) rather than being chapter-gated.

## Safety-net tags

Each chapter has a `-start` and a `-done` tag. `cN-done` is the reference answer
for chapter N; `cN-start` is identical to `c(N-1)-done`.

| Tag | State |
|---|---|
| `c1-start` | clean starter — all stubs empty (this is what you clone) |
| `c1-done` | C1 filled · C2–C4 stubbed |
| `c2-start` | == `c1-done` |
| `c2-done` | C1+C2 filled · C3–C4 stubbed |
| `c3-start` | == `c2-done` |
| `c3-done` | C1+C2+C3 filled · C4 stubbed |
| `c4-start` | == `c3-done` |
| `c4-done` | everything filled (== the complete reference) |

**If you fall behind or your code breaks unrecoverably**, jump to the next
chapter boundary:

```bash
git stash            # park your work
git checkout c2-done # rejoin with C1+C2 already correct, ready to start C3
```

## Running tests as you go

`pytest` on a fresh `c1-start` **collects but skips** the tests whose chapter you
have not built yet (they probe whether the code is still a stub), so you see
skips, not a wall of errors. As you implement each chapter, its tests activate:

- C2 → `app/rag/tests/test_fusion.py` runs
- C3 → `app/agent/tests/test_hitl.py`, `test_durable.py`, `test_injection.py` run
  (and `test_tools.py` / `test_keyword.py` when a local Postgres is up)

Tests needing a real `OPENAI_API_KEY` (`tests/e2e/test_retrieval.py`) or Postgres
skip locally and run in CI.
