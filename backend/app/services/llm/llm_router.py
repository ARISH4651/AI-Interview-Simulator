"""
LLM Router - Intelligently routes requests to Gemini or Groq based on rate limits
"""
from app.services.llm.gemini_client import gemini_client
from app.services.llm.groq_client import groq_client
from app.services.llm.rate_limiter import rate_limiter
from typing import Dict, Optional
import time

class LLMRouter:
    """Routes LLM requests to available providers"""
    
    def generate_question(self, context: str, interview_type: str, 
                         difficulty: str = "medium") -> str:
        """Generate question using best available provider"""
        provider = rate_limiter.get_best_provider()
        
        try:
            if provider == "gemini":
                rate_limiter.record_gemini_call()
                return gemini_client.generate_question(context, interview_type, difficulty)
            else:
                rate_limiter.record_groq_call()
                return groq_client.generate_question(context, interview_type, difficulty)
        except Exception as e:
            print(f"Error with {provider}, trying alternative...")
            # Try alternative provider
            if provider == "gemini":
                rate_limiter.record_groq_call()
                return groq_client.generate_question(context, interview_type, difficulty)
            else:
                time.sleep(1)  # Brief wait before retry
                rate_limiter.record_gemini_call()
                return gemini_client.generate_question(context, interview_type, difficulty)
    
    def generate_followup(self, question: str, answer: str, context: str) -> str:
        """Generate follow-up question"""
        provider = rate_limiter.get_best_provider()
        
        try:
            if provider == "gemini":
                rate_limiter.record_gemini_call()
                return gemini_client.generate_followup(question, answer, context)
            else:
                rate_limiter.record_groq_call()
                return groq_client.generate_followup(question, answer, context)
        except Exception as e:
            print(f"Error with {provider}, trying alternative...")
            if provider == "gemini":
                rate_limiter.record_groq_call()
                return groq_client.generate_followup(question, answer, context)
            else:
                time.sleep(1)
                rate_limiter.record_gemini_call()
                return gemini_client.generate_followup(question, answer, context)
    
    def evaluate_answer(self, question: str, answer: str, 
                       ideal_answer: Optional[str] = None) -> Dict:
        """Evaluate answer using best available provider"""
        provider = rate_limiter.get_best_provider()
        
        try:
            if provider == "gemini":
                rate_limiter.record_gemini_call()
                return gemini_client.evaluate_answer(question, answer, ideal_answer)
            else:
                rate_limiter.record_groq_call()
                return groq_client.evaluate_answer(question, answer, ideal_answer)
        except Exception as e:
            print(f"Error with {provider}, trying alternative...")
            if provider == "gemini":
                rate_limiter.record_groq_call()
                return groq_client.evaluate_answer(question, answer, ideal_answer)
            else:
                time.sleep(1)
                rate_limiter.record_gemini_call()
                return gemini_client.evaluate_answer(question, answer, ideal_answer)
    
    def analyze_resume(self, resume_text: str) -> Dict:
        """Analyze resume (Gemini only for now)"""
        rate_limiter.record_gemini_call()
        return gemini_client.analyze_resume(resume_text)
    
    def get_rate_limit_stats(self) -> Dict:
        """Get current rate limit statistics"""
        return rate_limiter.get_stats()

# Singleton instance
llm_router = LLMRouter()
