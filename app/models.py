from pydantic import BaseModel, Field
from typing import List, Optional

class AnswerEvaluationRequest(BaseModel):
    candidate_id: int
    interview_session_id: int
    question_id: int
    job_role: str
    question_text: str
    ideal_answer: str
    key_points: List[str]
    candidate_answer: str

class AnswerScore(BaseModel):
    accuracy_score: float = Field(..., ge=0, le=100)
    relevance_score: float = Field(..., ge=0, le=100)
    communication_score: float = Field(..., ge=0, le=100)
    sentiment: str
    confidence: str
    overall_score: float = Field(..., ge=0, le=100)
    strengths: List[str]
    weaknesses: List[str]
    improvement_tips: List[str]

class SummaryRequest(BaseModel):
    candidate_name: str
    job_role: str
    interview_session_id: int
    evaluations: List[dict]

class SummaryResponse(BaseModel):
    overall_rating_10: float = Field(..., ge=0, le=10)
    summary_paragraphs: List[str]
    strengths: List[str]
    improvement_areas: List[str]
    learning_path: List[str]
    recommendation: str
    pdf_path: Optional[str] = None

class AdaptiveRequest(BaseModel):
    job_role: str
    recent_history: List[dict]

class AdaptiveResponse(BaseModel):
    next_difficulty: str
    reason: str

class STTResponse(BaseModel):
    text: str

class ErrorResponse(BaseModel):
    error: bool = True
    message: str
    status_code: int
