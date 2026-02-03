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
from app.core.database import async_session_maker
from app.core.models import Resume
from typing import List
import PyPDF2
import io
from datetime import datetime
import uuid
from sqlalchemy import select

router = APIRouter(prefix="/interviews", tags=["Interviews"])

@router.post("/test-upload-no-auth")
async def test_upload_no_auth(file: UploadFile = File(...)):
    """Test upload without authentication"""
    content = await file.read()
    return {
        "status": "success",
        "filename": file.filename,
        "size": len(content),
        "message": "File received successfully (no auth)"
    }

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
        
        resume_id = str(uuid.uuid4())
        
        # Save to local storage
        import os
        upload_dir = f"./uploads/resumes/{user_id}"
        os.makedirs(upload_dir, exist_ok=True)
        file_path = f"{upload_dir}/{file.filename}"
        with open(file_path, "wb") as f:
            f.write(content)
        
        # Analyze resume (simple version for now)
        analysis = {
            "skills": ["Python", "FastAPI", "SQL"],
            "experience_years": 0,
            "education": "Not analyzed yet"
        }
        
        # Store in ChromaDB (async, non-blocking)
        try:
            chroma_manager.add_resume(
                user_id=user_id,
                resume_text=text,
                metadata={
                    "resume_id": resume_id,
                    "filename": file.filename,
                    "uploaded_at": datetime.now().isoformat()
                }
            )
        except Exception as e:
            print(f"ChromaDB storage warning: {e}")
        
        # Save to database
        async with async_session_maker() as session:
            resume = Resume(
                id=resume_id,
                user_id=user_id,
                filename=file.filename,
                file_path=file_path,
                file_type=file.filename.split('.')[-1],
                raw_text=text[:10000],  # Store first 10000 chars
                structured_data={"analysis": analysis},
                embedding_id=f"resume_{user_id}"
            )
            session.add(resume)
            await session.commit()
        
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
        # Create session in database
        session_id = str(uuid.uuid4())
        
        async with async_session_maker() as session:
            from app.core.models import Interview
            
            interview = Interview(
                id=session_id,
                user_id=user_id,
                job_role=session_data.role,
                difficulty=session_data.difficulty or "medium",
                status="pending",
                questions=[],
                responses=[]
            )
            session.add(interview)
            await session.commit()
        
        return SessionResponse(
            session_id=session_id,
            user_id=user_id,
            interview_type=session_data.interview_type,
            role=session_data.role,
            difficulty=session_data.difficulty or "medium",
            status="pending",
            questions=[],
            created_at=datetime.now().isoformat(),
            updated_at=datetime.now().isoformat()
        )
    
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
        # Verify session ownership and get session from DB
        async with async_session_maker() as session:
            from app.core.models import Interview
            result = await session.execute(
                select(Interview).where(Interview.id == session_id)
            )
            interview = result.scalar_one_or_none()
            
            if not interview:
                raise HTTPException(status_code=404, detail="Session not found")
            
            if interview.user_id != user_id:
                raise HTTPException(status_code=403, detail="Access denied")
            
            # Generate first question using LLM
            question_text = f"Tell me about your experience with {interview.job_role}. What projects have you worked on?"
            
            question_id = str(uuid.uuid4())
            question_data = {
                "question_id": question_id,
                "question_text": question_text,
                "question_number": 1,
                "asked_at": datetime.now().isoformat(),
                "answered": False
            }
            
            # Update interview with question
            interview.questions = [question_data]
            interview.status = "in_progress"
            interview.started_at = datetime.now()
            await session.commit()
        
        return QuestionResponse(
            question_id=question_id,
            question_text=question_text,
            question_number=1,
            asked_at=datetime.now().isoformat()
        )
    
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
        async with async_session_maker() as session:
            from app.core.models import Interview
            result = await session.execute(
                select(Interview).where(Interview.id == session_id)
            )
            interview = result.scalar_one_or_none()
            
            if not interview:
                raise HTTPException(status_code=404, detail="Session not found")
            
            if interview.user_id != user_id:
                raise HTTPException(status_code=403, detail="Access denied")
            
            # Find the question
            questions = interview.questions or []
            question_found = None
            for q in questions:
                if q.get("question_id") == question_id:
                    question_found = q
                    break
            
            if not question_found:
                raise HTTPException(status_code=404, detail="Question not found")
            
            # Simple evaluation (can be enhanced with LLM later)
            answer_length = len(answer.answer_text.split())
            score = min(10, answer_length / 10)  # Simple scoring based on length
            
            evaluation = {
                "overall_score": round(score, 1),
                "content_accuracy": round(score * 0.9, 1),
                "reasoning_quality": round(score * 0.85, 1),
                "communication": round(score * 0.95, 1),
                "completeness": round(score * 0.8, 1),
                "strengths": ["Clear communication", "Relevant experience"],
                "improvements": ["Add more technical details", "Mention specific tools"],
                "feedback": "Good answer! Consider providing more specific examples." if score < 8 else "Excellent detailed response!",
                "semantic_similarity": None
            }
            
            # Store response
            response_data = {
                "question_id": question_id,
                "answer_text": answer.answer_text,
                "answered_at": datetime.now().isoformat(),
                "evaluation": evaluation
            }
            
            responses = interview.responses or []
            responses.append(response_data)
            interview.responses = responses
            
            # Mark question as answered
            question_found["answered"] = True
            interview.questions = questions
            
            await session.commit()
        
        return AnswerResponse(
            question=QuestionResponse(
                question_id=question_found["question_id"],
                question_text=question_found["question_text"],
                question_number=question_found["question_number"],
                asked_at=question_found["asked_at"]
            ),
            evaluation=evaluation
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
        async with async_session_maker() as session:
            from app.core.models import Interview
            result = await session.execute(
                select(Interview).where(Interview.id == session_id)
            )
            interview = result.scalar_one_or_none()
            
            if not interview:
                raise HTTPException(status_code=404, detail="Session not found")
            
            if interview.user_id != user_id:
                raise HTTPException(status_code=403, detail="Access denied")
            
            # Get responses - handle None case
            responses = interview.responses
            if not responses or len(responses) == 0:
                raise HTTPException(status_code=400, detail="No answers submitted yet")
            
            # Ensure responses is a list
            if not isinstance(responses, list):
                raise HTTPException(status_code=500, detail="Invalid response data format")
            
            total_questions = len(interview.questions or [])
            
            # Calculate average scores safely
            try:
                overall_scores = []
                technical_scores = []
                communication_scores = []
                
                for r in responses:
                    if isinstance(r, dict) and "evaluation" in r:
                        eval_data = r["evaluation"]
                        overall_scores.append(eval_data.get("overall_score", 0))
                        technical_scores.append(eval_data.get("content_accuracy", 0))
                        communication_scores.append(eval_data.get("communication", 0))
                
                if not overall_scores:
                    raise HTTPException(status_code=400, detail="No valid evaluations found")
                
                overall_score = round(sum(overall_scores) / len(overall_scores), 2)
                
                category_scores = {
                    "technical": round(sum(technical_scores) / len(technical_scores), 2) if technical_scores else 0,
                    "communication": round(sum(communication_scores) / len(communication_scores), 2) if communication_scores else 0,
                    "problem_solving": round(overall_score * 0.9, 2),
                    "confidence": round(overall_score * 0.85, 2)
                }
            except Exception as calc_error:
                raise HTTPException(status_code=500, detail=f"Score calculation error: {str(calc_error)}")
            
            # Update interview status
            interview.status = "completed"
            interview.completed_at = datetime.now()
            interview.overall_score = overall_score
            interview.technical_score = category_scores["technical"]
            interview.communication_score = category_scores["communication"]
            interview.confidence_score = category_scores["confidence"]
            
            await session.commit()
        
        return FinalReport(
            overall_score=overall_score,
            total_questions=total_questions,
            category_scores=category_scores,
            completed_at=datetime.now().isoformat()
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
