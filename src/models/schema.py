from typing import List, Optional
from pydantic import BaseModel, Field

class Participant(BaseModel):
    name: str = Field(description="Name of the participant. Use 'Unknown Speaker X' if name is not identifiable.")
    role: Optional[str] = Field(None, description="Role or title of the participant, if mentioned.")
    
class Decision(BaseModel):
    decision: str = Field(description="The decision that was made.")
    context: Optional[str] = Field(None, description="Brief context or reason for the decision.")

class ActionItem(BaseModel):
    task: str = Field(description="The action item or task to be completed.")
    assignee: Optional[str] = Field(None, description="The person assigned to the task, if mentioned.")
    due_date: Optional[str] = Field(None, description="The deadline or timeframe for the task, if mentioned.")

class OpenQuestion(BaseModel):
    question: str = Field(description="An unresolved question raised during the meeting.")
    context: Optional[str] = Field(None, description="Context around why the question was raised.")

class MeetingSummary(BaseModel):
    executive_summary: str = Field(description="A concise summary of the entire meeting.")
    key_discussion_points: List[str] = Field(description="A list of the main topics and points discussed.")

class MeetingReport(BaseModel):
    summary: MeetingSummary
    participants: List[Participant]
    decisions: List[Decision]
    action_items: List[ActionItem]
    open_questions: List[OpenQuestion]

class ReportEvaluation(BaseModel):
    is_satisfactory: bool = Field(description="True if the report meets all requirements and accurately reflects the transcript without hallucinations.")
    feedback: str = Field(description="Detailed feedback on what is missing or incorrect. Leave empty if satisfactory.")
    score: int = Field(description="Quality score from 1 to 10.")
