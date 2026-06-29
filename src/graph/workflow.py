import os
import json
import uuid
from typing import Literal
from langgraph.graph import StateGraph, START, END
from .state import MeetingState
from ..agents.nodes import (
    input_validation_node,
    speech_to_text_node,
    unified_extraction_node,
    markdown_report_generator_node,
    report_evaluation_node
)
from ..config.settings import settings

def should_transcribe(state: MeetingState) -> Literal["speech_to_text_node", "unified_extraction_node", "end"]:
    if state.get("errors"):
        return "end"
    if state.get("input_type") == "audio":
        return "speech_to_text_node"
    return "unified_extraction_node"

def has_errors(state: MeetingState) -> Literal["end", "continue"]:
    if state.get("errors"):
        return "end"
    return "continue"

def check_evaluation(state: MeetingState) -> Literal["retry", "end"]:
    if state.get("is_satisfactory") is True or state.get("revision_count", 0) >= 2:
        return "end"
    return "retry"

def build_workflow() -> StateGraph:
    workflow = StateGraph(MeetingState)
    
    workflow.add_node("input_validation_node", input_validation_node)
    workflow.add_node("speech_to_text_node", speech_to_text_node)
    workflow.add_node("unified_extraction_node", unified_extraction_node)
    workflow.add_node("markdown_report_generator_node", markdown_report_generator_node)
    workflow.add_node("report_evaluation_node", report_evaluation_node)
    
    workflow.add_edge(START, "input_validation_node")
    workflow.add_conditional_edges(
        "input_validation_node",
        should_transcribe,
        {
            "speech_to_text_node": "speech_to_text_node",
            "unified_extraction_node": "unified_extraction_node",
            "end": END
        }
    )
    workflow.add_edge("speech_to_text_node", "unified_extraction_node")
    
    workflow.add_conditional_edges(
        "unified_extraction_node",
        has_errors,
        {
            "continue": "markdown_report_generator_node",
            "end": END
        }
    )
    
    workflow.add_edge("markdown_report_generator_node", "report_evaluation_node")
    
    workflow.add_conditional_edges(
        "report_evaluation_node",
        check_evaluation,
        {
            "retry": "unified_extraction_node",
            "end": END
        }
    )
    
    return workflow.compile()

def execute_workflow(input_file: str) -> MeetingState:
    run_id = str(uuid.uuid4())
    initial_state = MeetingState(
        run_id=run_id,
        input_file=input_file,
        input_type="",
        transcript="",
        cleaned_transcript="",
        speakers=[],
        summary={},
        action_items=[],
        decisions=[],
        open_questions=[],
        markdown_report="",
        is_satisfactory=False,
        evaluation_feedback="",
        evaluation_score=0,
        revision_count=0,
        execution_metadata={},
        errors=[]
    )
    
    app = build_workflow()
    final_state = app.invoke(initial_state)
    
    # Persistence
    save_path = os.path.join(settings.EXECUTIONS_DIR, f"{run_id}.json")
    with open(save_path, "w", encoding="utf-8") as f:
        json.dump(final_state, f, indent=2, ensure_ascii=False)
        
    if final_state.get("markdown_report"):
        report_path = os.path.join(settings.REPORTS_DIR, f"report_{run_id}.md")
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(final_state["markdown_report"])
            
    return final_state
