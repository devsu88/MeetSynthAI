from typing import TypedDict, Optional, Any, Dict, List

class MeetingState(TypedDict):
    run_id: str
    input_file: str
    input_type: str # "audio" or "text"
    transcript: str
    cleaned_transcript: str
    
    # Structured Extracted Information
    speakers: List[Dict[str, Any]]
    summary: Dict[str, Any]
    action_items: List[Dict[str, Any]]
    decisions: List[Dict[str, Any]]
    open_questions: List[Dict[str, Any]]
    
    # Final Output
    markdown_report: str
    
    # Evaluation Loop
    is_satisfactory: bool
    evaluation_feedback: str
    evaluation_score: int
    revision_count: int
    
    # Execution metadata
    execution_metadata: Dict[str, Any]
    errors: List[str]
