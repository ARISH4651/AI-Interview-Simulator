"""
Google Gemini LLM Client
FREE TIER: 15 requests per minute
"""
from langchain_google_genai import ChatGoogleGenerativeAI
from app.core.config import settings
from typing import Optional, Dict
import json

class GeminiClient:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            google_api_key=settings.GEMINI_API_KEY,
            temperature=0.7,
            max_output_tokens=1024
        )
    
    def generate_question(self, context: str, interview_type: str, 
                         difficulty: str = "medium") -> str:
        """Generate interview question based on context"""
        prompt = f"""You are an expert interviewer conducting a {interview_type} interview.

Context: {context}
Difficulty: {difficulty}

Generate ONE specific, thoughtful interview question. Return ONLY the question, nothing else."""

        try:
            response = self.llm.invoke(prompt)
            return response.content.strip()
        except Exception as e:
            print(f"Gemini question generation error: {e}")
            raise
    
    def generate_followup(self, question: str, answer: str, context: str) -> str:
        """Generate contextual follow-up question"""
        prompt = f"""Based on the candidate's answer, generate a relevant follow-up question.

Original Question: {question}
Candidate's Answer: {answer}
Context: {context}

Generate ONE follow-up question that:
1. Probes deeper into their answer
2. Tests their understanding
3. Explores related concepts

Return ONLY the follow-up question."""

        try:
            response = self.llm.invoke(prompt)
            return response.content.strip()
        except Exception as e:
            print(f"Gemini follow-up error: {e}")
            raise
    
    def evaluate_answer(self, question: str, answer: str, 
                       ideal_answer: Optional[str] = None) -> Dict:
        """Evaluate candidate's answer"""
        ideal_context = f"\nIdeal Answer Reference: {ideal_answer}" if ideal_answer else ""
        
        prompt = f"""Evaluate this interview answer objectively.

Question: {question}
Candidate's Answer: {answer}{ideal_context}

Provide evaluation in this EXACT JSON format:
{{
    "overall_score": <0-100>,
    "content_accuracy": <0-100>,
    "reasoning_quality": <0-100>,
    "communication": <0-100>,
    "completeness": <0-100>,
    "strengths": ["strength1", "strength2"],
    "improvements": ["improvement1", "improvement2"],
    "feedback": "Brief constructive feedback"
}}

Return ONLY valid JSON, no other text."""

        try:
            response = self.llm.invoke(prompt)
            content = response.content.strip()
            
            # Extract JSON if wrapped in markdown
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            
            evaluation = json.loads(content)
            return evaluation
        except Exception as e:
            print(f"Gemini evaluation error: {e}")
            # Return default evaluation on error
            return {
                "overall_score": 50,
                "content_accuracy": 50,
                "reasoning_quality": 50,
                "communication": 50,
                "completeness": 50,
                "strengths": ["Attempted the question"],
                "improvements": ["Could provide more detail"],
                "feedback": "Unable to fully evaluate at this time."
            }
    
    def analyze_resume(self, resume_text: str) -> Dict:
        """Analyze resume and extract key information"""
        prompt = f"""Analyze this resume and extract key information.

Resume:
{resume_text}

Provide analysis in this EXACT JSON format:
{{
    "skills": ["skill1", "skill2", ...],
    "experience_years": <number>,
    "key_projects": ["project1", "project2"],
    "strengths": ["strength1", "strength2"],
    "areas_to_probe": ["area1", "area2"],
    "suggested_questions": ["question1", "question2"]
}}

Return ONLY valid JSON."""

        try:
            response = self.llm.invoke(prompt)
            content = response.content.strip()
            
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            
            analysis = json.loads(content)
            return analysis
        except Exception as e:
            print(f"Gemini resume analysis error: {e}")
            return {
                "skills": [],
                "experience_years": 0,
                "key_projects": [],
                "strengths": [],
                "areas_to_probe": [],
                "suggested_questions": []
            }

# Singleton instance
gemini_client = GeminiClient()
