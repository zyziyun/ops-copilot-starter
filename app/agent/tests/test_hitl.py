"""The most important test: a write action never runs without human approval.

C3 write-together: you build this test live. Until then it is skipped so a fresh
clone shows no failures.
"""
import pytest

pytestmark = pytest.mark.skip(
    reason="C3 write-together: implement the HITL approval test"
)


def test_write_pauses_for_approval_then_executes():
    # TODO (write together, C3): build_graph(memory_checkpointer, model=<scripted
    # fake>) where the fake first emits a terminate_query tool call, then a final
    # text. monkeypatch app.agent.tools.terminate_query to a recorder. Invoke a
    # write request; assert agent.aget_state(cfg).next == ("approval",) and the
    # recorder was NOT called. Then ainvoke(Command(resume="approve"), cfg) and
    # assert the recorder ran exactly once. (See app/testing.py: ScriptedChatModel
    # and the memory_checkpointer fixture in app/conftest.py.)
    ...
