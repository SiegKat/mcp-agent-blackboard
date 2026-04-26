import json

from mcp_research_collective.orchestrator import (
    CollectiveOrchestrator,
    run_collective,
)


def test_handle_returns_structured_answer_with_what_section():
    orch = CollectiveOrchestrator()
    answer = orch.handle("What is the role of a Faculty Senate?")
    assert "**What it is**" in answer
    # Pure 'what' question should NOT trigger why/how sections.
    assert "**Why it matters**" not in answer
    assert "**How it works**" not in answer


def test_why_question_triggers_why_section():
    orch = CollectiveOrchestrator()
    answer = orch.handle("Why would a university benefit from a Faculty Senate?")
    assert "**Why it matters**" in answer


def test_how_question_triggers_how_section():
    orch = CollectiveOrchestrator()
    answer = orch.handle("How is a Faculty Senate implemented in practice?")
    assert "**How it works**" in answer


def test_combined_question_triggers_all_three_sections():
    orch = CollectiveOrchestrator()
    answer = orch.handle(
        "What is a Faculty Senate, why have one, and how is it built?"
    )
    assert "**What it is**" in answer
    assert "**Why it matters**" in answer
    assert "**How it works**" in answer


def test_blackboard_state_includes_user_prompt_and_final_answer():
    orch = CollectiveOrchestrator()
    orch.handle("What is a Faculty Senate?")
    state = json.loads(orch.dump_state())
    assert "session.user_prompt" in state
    assert "answer.v1" in state
    assert "task.list" in state


def test_run_collective_returns_answer_and_state_json():
    answer, state_json = run_collective("What is a Faculty Senate?")
    assert "**What it is**" in answer
    state = json.loads(state_json)
    assert "answer.v1" in state
