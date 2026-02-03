"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

# Auth Schemas
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    display_name: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    email: str

# Interview Session Schemas
class SessionCreate(BaseModel):
    interview_type: str = Field(description="technical, behavioral, hr, or mixed")
    role: str = Field(description="Target role, e.g., Software Engineer")
    difficulty: str = Field(default="medium", description="easy, medium, or hard")

class SessionResponse(BaseModel):
    session_id: str
    user_id: str
    interview_type: str
    role: str
    difficulty: str
    status: str
    created_at: str

# Question Schemas
class QuestionResponse(BaseModel):
    question_id: str
    question_text: str
    question_number: int
    asked_at: str
    is_followup: Optional[bool] = False
    parent_question_id: Optional[str] = None

# Answer Schemas
class AnswerSubmit(BaseModel):
    answer_text: str = Field(min_length=10, description="Answer must be at least 10 characters")

class EvaluationResponse(BaseModel):
    overall_score: float
    content_accuracy: float
    reasoning_quality: float
    communication: float
    completeness: float
    strengths: List[str]
    improvements: List[str]
    feedback: str
    semantic_similarity: Optional[float] = None

class AnswerResponse(BaseModel):
    question: QuestionResponse
    evaluation: EvaluationResponse

# Resume Schemas
class ResumeUploadResponse(BaseModel):
    resume_id: str
    file_name: str
    file_size: int
    uploaded_at: str
    analysis: Optional[Dict] = None

# Report Schemas
class FinalReport(BaseModel):
    overall_score: float
    total_questions: int
    category_scores: Dict[str, float]
    completed_at: str

class SessionDetail(BaseModel):
    session_id: str
    user_id: str
    interview_type: str
    role: str
    status: str
    questions: List[Dict]
    final_report: Optional[FinalReport] = None
    created_at: str

# Stats Schemas
class RateLimitStats(BaseModel):
    gemini: Dict[str, Any]
    groq: Dict[str, Any]

# Generic Response
class MessageResponse(BaseModel):
    message: str
    success: bool = True

class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
