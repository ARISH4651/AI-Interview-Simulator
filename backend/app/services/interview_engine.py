"""
Interview Engine - Core interview orchestration logic
"""
from app.services.rag.chroma_store import chroma_manager
from app.services.llm.llm_router import llm_router
from app.core.database import async_session_maker
from app.core.models import Interview, User
from typing import Dict, List, Optional
from datetime import datetime
from sqlalchemy import select
import uuid

class InterviewEngine:
    """Orchestrates interview sessions with RAG-enhanced intelligence"""
    
    def __init__(self):
        # Use database session for data storage
        pass
    
    async def create_session(self, user_id: str, interview_type: str, 
                       role: str, difficulty: str = "medium") -> Dict:
        """Create a new interview session"""
        session_id = str(uuid.uuid4())
        
        session_data = {
            "session_id": session_id,
            "user_id": user_id,
            "interview_type": interview_type,
            "role": role,
            "difficulty": difficulty,
            "status": "active",
            "questions": [],
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        # Save to Firestore
        self.db.collection("sessions").document(session_id).set(session_data)
        
        return session_data
    
    def get_session(self, session_id: str) -> Optional[Dict]:
        """Get session by ID"""
        doc = self.db.collection("sessions").document(session_id).get()
        if doc.exists:
            return doc.to_dict()
        return None
    
    def generate_first_question(self, session_id: str, user_id: str) -> Dict:
        """Generate the first question for interview"""
        session = self.get_session(session_id)
        if not session:
            raise ValueError("Session not found")
        
        # Get user resume context (if available)
        resume = chroma_manager.get_resume(user_id)
        resume_context = resume["text"] if resume else "General candidate"
        
        # Build context
        context = f"""
        Interview Type: {session['interview_type']}
        Role: {session['role']}
        Difficulty: {session['difficulty']}
        Candidate Background: {resume_context[:500]}
        """
        
        # Generate question using LLM
        question_text = llm_router.generate_question(
            context=context,
            interview_type=session['interview_type'],
            difficulty=session['difficulty']
        )
        
        # Create question object
        question = {
            "question_id": str(uuid.uuid4()),
            "question_text": question_text,
            "question_number": 1,
            "asked_at": datetime.now().isoformat(),
            "answered": False
        }
        
        # Update session
        session["questions"].append(question)
        session["current_question"] = question
        session["updated_at"] = datetime.now().isoformat()
        
        self.db.collection("sessions").document(session_id).update({
            "questions": session["questions"],
            "current_question": question,
            "updated_at": session["updated_at"]
        })
        
        return question
    
    def submit_answer(self, session_id: str, question_id: str, 
                     answer_text: str) -> Dict:
        """Submit answer and get evaluation"""
        session = self.get_session(session_id)
        if not session:
            raise ValueError("Session not found")
        
        # Find the question
        question = None
        for q in session["questions"]:
            if q["question_id"] == question_id:
                question = q
                break
        
        if not question:
            raise ValueError("Question not found")
        
        # Get ideal answer from vector store (if available)
        ideal_answer_data = chroma_manager.get_ideal_answer(question_id)
        ideal_answer = ideal_answer_data["text"] if ideal_answer_data else None
        
        # Evaluate answer using LLM
        evaluation = llm_router.evaluate_answer(
            question=question["question_text"],
            answer=answer_text,
            ideal_answer=ideal_answer
        )
        
        # Calculate semantic similarity if ideal answer exists
        if ideal_answer:
            similarity = chroma_manager.semantic_similarity(answer_text, ideal_answer)
            evaluation["semantic_similarity"] = round(similarity * 100, 2)
        
        # Update question with answer and evaluation
        question["answer_text"] = answer_text
        question["answered"] = True
        question["answered_at"] = datetime.now().isoformat()
        question["evaluation"] = evaluation
        
        # Update session
        self.db.collection("sessions").document(session_id).update({
            "questions": session["questions"],
            "updated_at": datetime.now().isoformat()
        })
        
        return {
            "question": question,
            "evaluation": evaluation
        }
    
    def generate_followup_question(self, session_id: str, 
                                   previous_question_id: str) -> Dict:
        """Generate contextual follow-up question"""
        session = self.get_session(session_id)
        if not session:
            raise ValueError("Session not found")
        
        # Find previous question and answer
        prev_question = None
        for q in session["questions"]:
            if q["question_id"] == previous_question_id:
                prev_question = q
                break
        
        if not prev_question or not prev_question.get("answered"):
            raise ValueError("Previous question not answered")
        
        # Build context
        context = f"""
        Interview Type: {session['interview_type']}
        Role: {session['role']}
        Previous Question: {prev_question['question_text']}
        Candidate's Answer: {prev_question['answer_text']}
        Evaluation Score: {prev_question['evaluation']['overall_score']}
        """
        
        # Generate follow-up
        followup_text = llm_router.generate_followup(
            question=prev_question['question_text'],
            answer=prev_question['answer_text'],
            context=context
        )
        
        # Create follow-up question
        followup = {
            "question_id": str(uuid.uuid4()),
            "question_text": followup_text,
            "question_number": len(session["questions"]) + 1,
            "is_followup": True,
            "parent_question_id": previous_question_id,
            "asked_at": datetime.now().isoformat(),
            "answered": False
        }
        
        # Update session
        session["questions"].append(followup)
        session["current_question"] = followup
        
        self.db.collection("sessions").document(session_id).update({
            "questions": session["questions"],
            "current_question": followup,
            "updated_at": datetime.now().isoformat()
        })
        
        return followup
    
    def end_session(self, session_id: str) -> Dict:
        """End interview session and calculate final score"""
        session = self.get_session(session_id)
        if not session:
            raise ValueError("Session not found")
        
        # Calculate aggregate scores
        total_score = 0
        total_questions = 0
        
        category_scores = {
            "content_accuracy": 0,
            "reasoning_quality": 0,
            "communication": 0,
            "completeness": 0
        }
        
        for question in session["questions"]:
            if question.get("answered") and question.get("evaluation"):
                eval_data = question["evaluation"]
                total_score += eval_data["overall_score"]
                total_questions += 1
                
                for key in category_scores:
                    if key in eval_data:
                        category_scores[key] += eval_data[key]
        
        # Calculate averages
        final_report = {
            "overall_score": round(total_score / total_questions, 2) if total_questions > 0 else 0,
            "total_questions": total_questions,
            "category_scores": {
                key: round(val / total_questions, 2) if total_questions > 0 else 0
                for key, val in category_scores.items()
            },
            "completed_at": datetime.now().isoformat()
        }
        
        # Update session
        self.db.collection("sessions").document(session_id).update({
            "status": "completed",
            "final_report": final_report,
            "updated_at": datetime.now().isoformat()
        })
        
        return final_report
    
    def get_user_sessions(self, user_id: str, limit: int = 10) -> List[Dict]:
        """Get all sessions for a user"""
        sessions = (
            self.db.collection("sessions")
            .where("user_id", "==", user_id)
            .order_by("created_at", direction="DESCENDING")
            .limit(limit)
            .stream()
        )
        
        return [session.to_dict() for session in sessions]

# Singleton instance
interview_engine = InterviewEngine()
