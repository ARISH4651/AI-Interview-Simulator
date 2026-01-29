"""
Groq LLM Client (Llama 3 - Ultra Fast)
FREE TIER: 30 requests per minute
"""
from groq import Groq
from app.core.config import settings
from typing import Optional, Dict
import json

class GroqClient:
    def __init__(self):
        self.client = Groq(api_key=settings.GROQ_API_KEY)
        self.model = "llama-3.1-70b-versatile"  # Fast and capable
    
    def generate_question(self, context: str, interview_type: str, 
                         difficulty: str = "medium") -> str:
        """Generate interview question"""
        prompt = f"""You are an expert interviewer conducting a {interview_type} interview.

Context: {context}
Difficulty: {difficulty}

Generate ONE specific, thoughtful interview question. Return ONLY the question, nothing else."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=200
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"Groq question generation error: {e}")
            raise
    
    def generate_followup(self, question: str, answer: str, context: str) -> str:
        """Generate follow-up question"""
        prompt = f"""Based on the candidate's answer, generate a relevant follow-up question.

Original Question: {question}
Candidate's Answer: {answer}
Context: {context}

Generate ONE follow-up question that probes deeper. Return ONLY the question."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=150
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"Groq follow-up error: {e}")
            raise
    
    def evaluate_answer(self, question: str, answer: str, 
                       ideal_answer: Optional[str] = None) -> Dict:
        """Evaluate answer"""
        ideal_context = f"\nIdeal Answer: {ideal_answer}" if ideal_answer else ""
        
        prompt = f"""Evaluate this interview answer.

Question: {question}
Answer: {answer}{ideal_context}

Return evaluation as JSON:
{{
    "overall_score": <0-100>,
    "content_accuracy": <0-100>,
    "reasoning_quality": <0-100>,
    "communication": <0-100>,
    "completeness": <0-100>,
    "strengths": ["point1", "point2"],
    "improvements": ["point1", "point2"],
    "feedback": "Brief feedback"
}}"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.5,
                max_tokens=500
            )
            
            content = response.choices[0].message.content.strip()
            
            # Extract JSON
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            
            evaluation = json.loads(content)
            return evaluation
        except Exception as e:
            print(f"Groq evaluation error: {e}")
            return {
                "overall_score": 50,
                "content_accuracy": 50,
                "reasoning_quality": 50,
                "communication": 50,
                "completeness": 50,
                "strengths": ["Attempted the question"],
                "improvements": ["Could provide more detail"],
                "feedback": "Unable to fully evaluate."
            }

# Singleton instance
groq_client = GroqClient()
