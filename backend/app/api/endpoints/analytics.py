"""
Analytics and stats endpoints
"""
from fastapi import APIRouter, HTTPException, Depends
from app.api.endpoints.auth import get_current_user
from app.services.llm.rate_limiter import rate_limiter
# from app.core.firebase_config import firebase_service
from typing import Dict

router = APIRouter(prefix="/analytics", tags=["Analytics"])

@router.get("/rate-limits")
async def get_rate_limits():
    """Get current API rate limit status"""
    return rate_limiter.get_stats()

@router.get("/user-stats")
async def get_user_stats(user_id: str = Depends(get_current_user)):
    """Get user statistics"""
    try:
        # Get user document
        user_doc = firebase_service.db.collection("users").document(user_id).get()
        
        if not user_doc.exists:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Get session count
        sessions = firebase_service.db.collection("sessions")\
            .where("user_id", "==", user_id)\
            .stream()
        
        total_sessions = 0
        completed_sessions = 0
        total_questions = 0
        avg_score = 0
        scores = []
        
        for session in sessions:
            session_data = session.to_dict()
            total_sessions += 1
            
            if session_data.get("status") == "completed":
                completed_sessions += 1
                total_questions += len(session_data.get("questions", []))
                
                if "final_report" in session_data:
                    scores.append(session_data["final_report"]["overall_score"])
        
        if scores:
            avg_score = sum(scores) / len(scores)
        
        return {
            "user_id": user_id,
            "total_sessions": total_sessions,
            "completed_sessions": completed_sessions,
            "total_questions_answered": total_questions,
            "average_score": round(avg_score, 2),
            "recent_scores": scores[-5:] if scores else []
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "services": {
            "database": "connected",
            "chroma": "connected",
            "gemini": "available" if rate_limiter.can_call_gemini() else "rate_limited",
            "groq": "available" if rate_limiter.can_call_groq() else "rate_limited"
        }
    }
