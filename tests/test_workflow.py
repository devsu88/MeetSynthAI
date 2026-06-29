import pytest
from src.graph.state import MeetingState
from src.models.schema import Participant, Decision, ActionItem, OpenQuestion, MeetingSummary

def test_meeting_state_initialization():
    state = MeetingState(
        run_id="test-123",
        input_file="test.md",
        input_type="text",
        transcript="Hello world",
        cleaned_transcript="Hello world",
        speakers=[],
        summary={},
        action_items=[],
        decisions=[],
        open_questions=[],
        markdown_report="",
        execution_metadata={},
        errors=[]
    )
    
    assert state["run_id"] == "test-123"
    assert state["input_type"] == "text"
    assert len(state["errors"]) == 0

def test_pydantic_models():
    # Test Participant
    p = Participant(name="Alice", role="Manager")
    assert p.name == "Alice"
    assert p.role == "Manager"
    
    # Test Decision
    d = Decision(decision="Use Python", context="Easy to read")
    assert d.decision == "Use Python"
    
    # Test ActionItem
    a = ActionItem(task="Write tests", assignee="Bob", due_date="Tomorrow")
    assert a.task == "Write tests"
    assert a.assignee == "Bob"
    
    # Test Summary
    s = MeetingSummary(executive_summary="Good meeting", key_discussion_points=["point 1"])
    assert s.executive_summary == "Good meeting"
    assert len(s.key_discussion_points) == 1
