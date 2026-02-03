"""
Database Models for AI Interview System
"""
from sqlalchemy import Column, String, Integer, Float, DateTime, Text, Boolean, JSON, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from app.core.database import Base

class User(Base):
    """User model"""
    __tablename__ = "users"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(String(100), unique=True, nullable=False)
    full_name = Column(String(255))
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = Column(DateTime)
    
    # Relationships
    resumes = relationship("Resume", back_populates="user", cascade="all, delete-orphan")
    interviews = relationship("Interview", back_populates="user", cascade="all, delete-orphan")
    analytics = relationship("UserAnalytics", back_populates="user", uselist=False, cascade="all, delete-orphan")

class Resume(Base):
    """Resume/CV model"""
    __tablename__ = "resumes"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)  # Local file path
    file_type = Column(String(50))  # pdf, docx, txt
    raw_text = Column(Text)  # Extracted text content
    structured_data = Column(JSON)  # Parsed resume data (skills, experience, etc.)
    embedding_id = Column(String(100))  # Reference to vector embedding
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="resumes")

class Interview(Base):
    """Interview session model"""
    __tablename__ = "interviews"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    job_role = Column(String(100), nullable=False)
    difficulty = Column(String(50))  # easy, medium, hard
    duration_minutes = Column(Integer)
    status = Column(String(50), default="pending")  # pending, in_progress, completed, cancelled
    
    # Interview data (JSON instead of JSONB/ARRAY for SQLite)
    questions = Column(JSON)  # List of questions asked
    responses = Column(JSON)  # User responses
    audio_recordings = Column(JSON)  # List of local file paths for audio files
    
    # Scoring
    overall_score = Column(Float)
    technical_score = Column(Float)
    communication_score = Column(Float)
    confidence_score = Column(Float)
    detailed_feedback = Column(JSON)
    
    # Timestamps
    scheduled_at = Column(DateTime)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="interviews")

class QuestionBank(Base):
    """Question bank with embeddings"""
    __tablename__ = "question_bank"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    question_text = Column(Text, nullable=False)
    category = Column(String(100), nullable=False)  # technical, behavioral, situational
    job_role = Column(String(100))
    difficulty = Column(String(50))
    tags = Column(JSON)  # List of tags stored as JSON
    ideal_answer = Column(Text)
    evaluation_criteria = Column(JSON)
    embedding_id = Column(String(100))  # Reference to vector embedding
    usage_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

class UserAnalytics(Base):
    """User analytics and progress tracking"""
    __tablename__ = "user_analytics"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"), unique=True, nullable=False)
    
    # Usage stats
    total_interviews = Column(Integer, default=0)
    total_questions_answered = Column(Integer, default=0)
    avg_score = Column(Float)
    best_score = Column(Float)
    
    # Skill tracking (JSON instead of JSONB/ARRAY)
    skill_scores = Column(JSON)  # {skill_name: avg_score}
    strengths = Column(JSON)  # List of strengths
    weaknesses = Column(JSON)  # List of weaknesses
    
    # Progress over time
    score_history = Column(JSON)  # [{"date": "2024-01-01", "score": 85}]
    
    # Timestamps
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="analytics")

class VectorEmbedding(Base):
    """Vector embeddings storage (stored in ChromaDB, not here)"""
    __tablename__ = "vector_embeddings"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    embedding_type = Column(String(50), nullable=False)  # resume, question, answer
    reference_id = Column(String(36), nullable=False)  # ID of related entity
    text_content = Column(Text, nullable=False)
    extra_metadata = Column(JSON)  # Additional metadata
    created_at = Column(DateTime, default=datetime.utcnow)

class RateLimitLog(Base):
    """Rate limiting logs"""
    __tablename__ = "rate_limit_logs"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    endpoint = Column(String(100))
    request_count = Column(Integer, default=1)
    window_start = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
