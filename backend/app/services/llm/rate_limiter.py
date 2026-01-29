"""
Rate Limiter for Free Tier APIs
Manages Gemini (15 RPM) and Groq (30 RPM) limits
"""
from collections import deque
from datetime import datetime, timedelta
from typing import Literal
from app.core.config import settings

LLMProvider = Literal["gemini", "groq"]

class RateLimiter:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(RateLimiter, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if not self._initialized:
            self.gemini_calls = deque()  # Track timestamps
            self.groq_calls = deque()
            self._initialized = True
    
    def _clean_old_calls(self, call_queue: deque, window_seconds: int = 60):
        """Remove calls outside the time window"""
        now = datetime.now()
        cutoff = now - timedelta(seconds=window_seconds)
        
        while call_queue and call_queue[0] < cutoff:
            call_queue.popleft()
    
    def can_call_gemini(self) -> bool:
        """Check if Gemini API can be called (15 RPM limit)"""
        self._clean_old_calls(self.gemini_calls)
        return len(self.gemini_calls) < settings.GEMINI_RPM_LIMIT
    
    def can_call_groq(self) -> bool:
        """Check if Groq API can be called (30 RPM limit)"""
        self._clean_old_calls(self.groq_calls)
        return len(self.groq_calls) < settings.GROQ_RPM_LIMIT
    
    def record_gemini_call(self):
        """Record a Gemini API call"""
        self.gemini_calls.append(datetime.now())
    
    def record_groq_call(self):
        """Record a Groq API call"""
        self.groq_calls.append(datetime.now())
    
    def get_best_provider(self) -> LLMProvider:
        """Get the best available LLM provider based on rate limits"""
        if self.can_call_gemini():
            return "gemini"
        elif self.can_call_groq():
            return "groq"
        else:
            # Default to Gemini and wait
            return "gemini"
    
    def get_stats(self) -> dict:
        """Get current rate limit statistics"""
        self._clean_old_calls(self.gemini_calls)
        self._clean_old_calls(self.groq_calls)
        
        return {
            "gemini": {
                "calls_last_minute": len(self.gemini_calls),
                "limit": settings.GEMINI_RPM_LIMIT,
                "available": self.can_call_gemini()
            },
            "groq": {
                "calls_last_minute": len(self.groq_calls),
                "limit": settings.GROQ_RPM_LIMIT,
                "available": self.can_call_groq()
            }
        }

# Singleton instance
rate_limiter = RateLimiter()
