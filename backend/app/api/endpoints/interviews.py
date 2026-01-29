"""
Interview session endpoints
"""
from fastapi import APIRouter, HTTPException, Depends, UploadFile, File
from app.schemas.schemas import (
    SessionCreate, SessionResponse, QuestionResponse, 
    AnswerSubmit, AnswerResponse, FinalReport, SessionDetail,
    MessageResponse, ResumeUploadResponse
)
from app.api.endpoints.auth import get_current_user
from app.services.interview_engine import interview_engine
from app.services.rag.chroma_store import chroma_manager
from app.services.llm.llm_router import llm_router
from app.core.firebase_config import firebase_service
from typing import List
import PyPDF2
import io
from datetime import datetime

router = APIRouter(prefix="/interviews", tags=["Interviews"])

@router.post("/upload-resume", response_model=ResumeUploadResponse)
async def upload_resume(
    file: UploadFile = File(...),
    user_id: str = Depends(get_current_user)
):
    """Upload and parse resume"""
    try:
        # Validate file type
        if not file.filename.endswith(('.pdf', '.txt')):
            raise HTTPException(status_code=400, detail="Only PDF and TXT files supported")
        
        # Read file
        content = await file.read()
        
        # Extract text
        if file.filename.endswith('.pdf'):
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(content))
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text()
        else:
            text = content.decode('utf-8')
        
        if not text or len(text) < 50:
            raise HTTPException(status_code=400, detail="Resume text too short or empty")
        
        # Store in ChromaDB
        resume_id = chroma_manager.add_resume(
            user_id=user_id,
            resume_text=text,
            metadata={
                "filename": file.filename,
                "uploaded_at": datetime.now().isoformat()
            }
        )
        
        # Upload to Firebase Storage
        bucket = firebase_service.bucket
        blob = bucket.blob(f"resumes/{user_id}/{file.filename}")
        blob.upload_from_string(content, content_type=file.content_type)
        
        # Analyze resume
        analysis = llm_router.analyze_resume(text)
        
        # Save to Firestore
        firebase_service.db.collection("users").document(user_id).update({
            "resume_uploaded": True,
            "resume_uploaded_at": datetime.now().isoformat(),
            "resume_analysis": analysis
        })
        
        return ResumeUploadResponse(
            resume_id=resume_id,
            file_name=file.filename,
            file_size=len(content),
            uploaded_at=datetime.now().isoformat(),
            analysis=analysis
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Resume upload failed: {str(e)}")

@router.post("/sessions", response_model=SessionResponse)
async def create_session(
    session_data: SessionCreate,
    user_id: str = Depends(get_current_user)
):
    """Create a new interview session"""
    try:
        session = interview_engine.create_session(
            user_id=user_id,
            interview_type=session_data.interview_type,
            role=session_data.role,
            difficulty=session_data.difficulty
        )
        
        return SessionResponse(**session)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/sessions/{session_id}", response_model=SessionDetail)
async def get_session(
    session_id: str,
    user_id: str = Depends(get_current_user)
):
    """Get session details"""
    try:
        session = interview_engine.get_session(session_id)
        
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        if session["user_id"] != user_id:
            raise HTTPException(status_code=403, detail="Access denied")
        
        return SessionDetail(**session)
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/sessions", response_model=List[SessionResponse])
async def list_sessions(
    user_id: str = Depends(get_current_user),
    limit: int = 10
):
    """List all sessions for current user"""
    try:
        sessions = interview_engine.get_user_sessions(user_id, limit)
        return [SessionResponse(**s) for s in sessions]
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/sessions/{session_id}/start", response_model=QuestionResponse)
async def start_interview(
    session_id: str,
    user_id: str = Depends(get_current_user)
):
    """Start interview and get first question"""
    try:
        # Verify session ownership
        session = interview_engine.get_session(session_id)
        if not session or session["user_id"] != user_id:
            raise HTTPException(status_code=403, detail="Access denied")
        
        # Generate first question
        question = interview_engine.generate_first_question(session_id, user_id)
        
        return QuestionResponse(**question)
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/sessions/{session_id}/questions/{question_id}/answer", response_model=AnswerResponse)
async def submit_answer(
    session_id: str,
    question_id: str,
    answer: AnswerSubmit,
    user_id: str = Depends(get_current_user)
):
    """Submit answer to a question"""
    try:
        # Verify session ownership
        session = interview_engine.get_session(session_id)
        if not session or session["user_id"] != user_id:
            raise HTTPException(status_code=403, detail="Access denied")
        
        # Submit answer and get evaluation
        result = interview_engine.submit_answer(
            session_id=session_id,
            question_id=question_id,
            answer_text=answer.answer_text
        )
        
        return AnswerResponse(
            question=QuestionResponse(**result["question"]),
            evaluation=result["evaluation"]
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/sessions/{session_id}/followup/{question_id}", response_model=QuestionResponse)
async def generate_followup(
    session_id: str,
    question_id: str,
    user_id: str = Depends(get_current_user)
):
    """Generate follow-up question"""
    try:
        # Verify session ownership
        session = interview_engine.get_session(session_id)
        if not session or session["user_id"] != user_id:
            raise HTTPException(status_code=403, detail="Access denied")
        
        # Generate follow-up
        followup = interview_engine.generate_followup_question(session_id, question_id)
        
        return QuestionResponse(**followup)
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/sessions/{session_id}/end", response_model=FinalReport)
async def end_session(
    session_id: str,
    user_id: str = Depends(get_current_user)
):
    """End interview session and get final report"""
    try:
        # Verify session ownership
        session = interview_engine.get_session(session_id)
        if not session or session["user_id"] != user_id:
            raise HTTPException(status_code=403, detail="Access denied")
        
        # End session
        report = interview_engine.end_session(session_id)
        
        return FinalReport(**report)
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
