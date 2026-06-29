import os
import json
import logging
from typing import cast
from ..graph.state import MeetingState
from ..services.whisper_service import WhisperService
from ..llm.openai_provider import OpenAIProvider
from ..models.schema import (
    MeetingSummary, Participant, Decision, ActionItem, OpenQuestion, MeetingReport, ReportEvaluation
)
from langchain_core.prompts import PromptTemplate
from pydantic import BaseModel

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s - [%(levelname)s] - %(name)s - %(message)s")

def get_prompt(filename: str) -> str:
    path = os.path.join(os.path.dirname(__file__), "..", "prompts", filename)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def input_validation_node(state: MeetingState) -> dict:
    logger.info("--- [NODE] Input Validation ---")
    file_path = state.get("input_file", "")
    errors = state.get("errors", []).copy()
    
    if not os.path.exists(file_path):
        logger.error(f"File not found: {file_path}")
        errors.append(f"File not found: {file_path}")
        return {"errors": errors}
        
    ext = os.path.splitext(file_path)[1].lower()
    if ext in [".mp3", ".wav", ".m4a"]:
        logger.info(f"Audio file detected: {ext}")
        return {"input_type": "audio"}
    elif ext in [".txt", ".md"]:
        logger.info(f"Text file detected: {ext}")
        with open(file_path, "r", encoding="utf-8") as f:
            transcript = f.read()
        return {"input_type": "text", "transcript": transcript}
    else:
        logger.error(f"Unsupported file type: {ext}")
        errors.append(f"Unsupported file type: {ext}")
        return {"errors": errors}

def speech_to_text_node(state: MeetingState) -> dict:
    logger.info("--- [NODE] Speech to Text ---")
    if state.get("input_type") != "audio":
        logger.info("Input is not audio, skipping STT.")
        return {}
        
    errors = state.get("errors", []).copy()
    try:
        service = WhisperService()
        logger.info("Starting audio transcription via Whisper API...")
        transcript = service.transcribe(state["input_file"])
        logger.info("Transcription completed.")
        return {"transcript": transcript}
    except Exception as e:
        logger.error(f"STT Error: {str(e)}")
        errors.append(f"STT Error: {str(e)}")
        return {"errors": errors}

def unified_extraction_node(state: MeetingState) -> dict:
    logger.info("--- [NODE] Unified Extraction ---")
    transcript = state.get("transcript")
    if not transcript:
        logger.warning("No transcript found to extract.")
        return {}
        
    llm = OpenAIProvider().get_model().with_structured_output(MeetingReport)
    prompt_text = get_prompt("unified_extraction.md")
    prompt = PromptTemplate.from_template(prompt_text)
    
    feedback_msg = ""
    if state.get("evaluation_feedback") and state.get("is_satisfactory") is False:
        logger.info("Applying previous evaluation feedback to extraction prompt...")
        feedback_msg = f"IMPORTANT - PREVIOUS EVALUATION FEEDBACK:\n{state['evaluation_feedback']}\nPlease fix these issues in this revision."
        
    chain = prompt | llm
    logger.info("Invoking LLM for structured extraction...")
    result = chain.invoke({"transcript": transcript, "feedback": feedback_msg})
    logger.info("Extraction completed.")
    
    return {
        "summary": result.summary.model_dump(),
        "speakers": [p.model_dump() for p in result.participants],
        "decisions": [d.model_dump() for d in result.decisions],
        "action_items": [a.model_dump() for a in result.action_items],
        "open_questions": [q.model_dump() for q in result.open_questions]
    }

def report_evaluation_node(state: MeetingState) -> dict:
    logger.info("--- [NODE] Report Evaluation ---")
    transcript = state.get("transcript")
    report = state.get("markdown_report")
    if not transcript or not report:
        logger.warning("Missing transcript or report, skipping evaluation.")
        return {}
        
    llm = OpenAIProvider().get_model().with_structured_output(ReportEvaluation)
    prompt_text = get_prompt("report_evaluation.md")
    prompt = PromptTemplate.from_template(prompt_text)
    
    extraction_prompt_text = get_prompt("unified_extraction.md").replace("{", "{{").replace("}", "}}")
    
    chain = prompt | llm
    logger.info("Invoking LLM for report evaluation...")
    result = chain.invoke({
        "transcript": transcript, 
        "report": report,
        "extraction_prompt": extraction_prompt_text
    })
    
    current_revisions = state.get("revision_count", 0)
    logger.info(f"Evaluation result: Satisfactory={result.is_satisfactory}, Score={result.score}/10")
    
    return {
        "is_satisfactory": result.is_satisfactory,
        "evaluation_feedback": result.feedback,
        "evaluation_score": result.score,
        "revision_count": current_revisions + 1
    }

def markdown_report_generator_node(state: MeetingState) -> dict:
    logger.info("--- [NODE] Markdown Generator ---")
    # Ensure no None types for lists
    speakers = state.get("speakers", []) or []
    decisions = state.get("decisions", []) or []
    action_items = state.get("action_items", []) or []
    open_questions = state.get("open_questions", []) or []
    summary = state.get("summary", {}) or {}
    
    logger.info("Generating markdown formatting...")
    md = "# Meeting Report\n\n"
    
    md += "## Executive Summary\n"
    md += f"{summary.get('executive_summary', 'N/A')}\n\n"
    
    md += "## Key Discussion Points\n"
    for point in summary.get('key_discussion_points', []):
        md += f"- {point}\n"
    md += "\n"
    
    md += "## Participants\n"
    for p in speakers:
        role = f" ({p.get('role')})" if p.get("role") else ""
        md += f"- **{p.get('name')}**{role}\n"
    md += "\n"
    
    md += "## Decisions\n"
    for d in decisions:
        context = f" *(Context: {d.get('context')})*" if d.get("context") else ""
        md += f"- **{d.get('decision')}**{context}\n"
    md += "\n"
    
    md += "## Action Items\n"
    for a in action_items:
        assignee = f" (Assignee: {a.get('assignee')})" if a.get("assignee") else ""
        due = f" [Due: {a.get('due_date')}]" if a.get("due_date") else ""
        md += f"- [ ] {a.get('task')}{assignee}{due}\n"
    md += "\n"
    
    md += "## Open Questions\n"
    for q in open_questions:
        context = f" *(Context: {q.get('context')})*" if q.get("context") else ""
        md += f"- {q.get('question')}{context}\n"
    md += "\n"
    
    logger.info("Markdown generation complete.")
    return {"markdown_report": md}
