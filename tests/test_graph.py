"""Graph behaviour tests. The LLM is replaced by a scripted fake, so no API key or network is needed."""

import pytest
from langchain_core.runnables import RunnableLambda

from src.agents import nodes
from src.graph.state import MeetingState
from src.graph.workflow import build_workflow, check_evaluation, has_errors, should_transcribe
from src.models.schema import (
    ActionItem,
    Decision,
    MeetingReport,
    MeetingSummary,
    OpenQuestion,
    Participant,
    ReportEvaluation,
)

REPORT = MeetingReport(
    summary=MeetingSummary(executive_summary="Budget approved.", key_discussion_points=["Q3 budget"]),
    participants=[Participant(name="Alice", role="Chair")],
    decisions=[Decision(decision="Approve the Q3 budget", context="Within limits")],
    action_items=[ActionItem(task="Send minutes", assignee="Bob", due_date="Friday")],
    open_questions=[OpenQuestion(question="Who owns the audit?")],
)


def initial_state(path: str) -> MeetingState:
    return MeetingState(
        run_id="t", input_file=path, input_type="", transcript="", cleaned_transcript="",
        speakers=[], summary={}, action_items=[], decisions=[], open_questions=[],
        markdown_report="", is_satisfactory=False, evaluation_feedback="", evaluation_score=0,
        revision_count=0, execution_metadata={}, errors=[],
    )


class FakeProvider:
    """Stands in for OpenAIProvider: records prompts and replays scripted evaluations."""

    evaluations: list[ReportEvaluation] = []
    extraction_prompts: list[str] = []

    def get_model(self):
        return self

    def with_structured_output(self, schema):
        if schema is MeetingReport:
            def extract(prompt_value):
                FakeProvider.extraction_prompts.append(prompt_value.to_string())
                return REPORT
            return RunnableLambda(extract)
        return RunnableLambda(lambda _: FakeProvider.evaluations.pop(0))


@pytest.fixture
def fake_llm(monkeypatch):
    FakeProvider.evaluations = []
    FakeProvider.extraction_prompts = []
    monkeypatch.setattr(nodes, "OpenAIProvider", FakeProvider)
    return FakeProvider


@pytest.fixture
def transcript(tmp_path):
    path = tmp_path / "meeting.txt"
    path.write_text("Alice: let's approve the Q3 budget.\nBob: agreed, I will send the minutes.", encoding="utf-8")
    return str(path)


def evaluation(ok: bool, feedback: str = "", score: int = 8) -> ReportEvaluation:
    return ReportEvaluation(is_satisfactory=ok, feedback=feedback, score=score)


def test_text_input_skips_speech_to_text():
    assert should_transcribe({"input_type": "text"}) == "unified_extraction_node"
    assert should_transcribe({"input_type": "audio"}) == "speech_to_text_node"
    assert should_transcribe({"input_type": "audio", "errors": ["boom"]}) == "end"


def test_errors_stop_the_graph():
    assert has_errors({"errors": ["x"]}) == "end"
    assert has_errors({"errors": []}) == "continue"


def test_retry_stops_when_satisfied_or_after_two_revisions():
    assert check_evaluation({"is_satisfactory": True, "revision_count": 1}) == "end"
    assert check_evaluation({"is_satisfactory": False, "revision_count": 1}) == "retry"
    assert check_evaluation({"is_satisfactory": False, "revision_count": 2}) == "end"


def test_unsupported_file_type_is_reported_without_calling_the_llm(fake_llm, tmp_path):
    bad = tmp_path / "slides.pptx"
    bad.write_text("x")
    final = build_workflow().invoke(initial_state(str(bad)))
    assert any("Unsupported file type" in e for e in final["errors"])
    assert fake_llm.extraction_prompts == []


def test_missing_file_is_reported(fake_llm, tmp_path):
    final = build_workflow().invoke(initial_state(str(tmp_path / "nope.txt")))
    assert any("File not found" in e for e in final["errors"])


def test_satisfactory_report_is_produced_in_one_pass(fake_llm, transcript):
    fake_llm.evaluations = [evaluation(True)]
    final = build_workflow().invoke(initial_state(transcript))

    assert len(fake_llm.extraction_prompts) == 1
    assert final["revision_count"] == 1
    report = final["markdown_report"]
    assert "Approve the Q3 budget" in report
    assert "- [ ] Send minutes (Assignee: Bob) [Due: Friday]" in report
    assert "Who owns the audit?" in report


def test_failed_evaluation_loops_back_with_feedback(fake_llm, transcript):
    fake_llm.evaluations = [evaluation(False, "Missing the audit owner", 4), evaluation(True)]
    final = build_workflow().invoke(initial_state(transcript))

    assert len(fake_llm.extraction_prompts) == 2
    assert "Missing the audit owner" not in fake_llm.extraction_prompts[0]
    assert "Missing the audit owner" in fake_llm.extraction_prompts[1]
    assert final["is_satisfactory"] is True
    assert final["revision_count"] == 2


def test_loop_gives_up_after_two_unsatisfactory_evaluations(fake_llm, transcript):
    fake_llm.evaluations = [evaluation(False, "bad", 3), evaluation(False, "still bad", 3)]
    final = build_workflow().invoke(initial_state(transcript))

    assert len(fake_llm.extraction_prompts) == 2
    assert final["is_satisfactory"] is False
    assert final["markdown_report"]
