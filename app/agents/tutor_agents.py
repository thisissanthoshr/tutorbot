"""
AI Agent orchestrator for TutorBot
Manages multi-agent workflows for adaptive learning
"""
import json
import logging
from typing import Dict, List, Any, Optional
from openai import OpenAI
import sympy
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import settings
from app.services.external_apis import WikipediaService, KhanAcademyService
from app.services.content_moderation import ContentModerationService

logger = logging.getLogger(__name__)

class TutorAgent:
    """
    Main TutorBot agent that orchestrates learning experience
    """
    
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.wikipedia = WikipediaService()
        self.khan_academy = KhanAcademyService()
        self.moderation = ContentModerationService()
        
        # Agent instructions
        self.system_prompt = """You are TutorBot, an adaptive AI STEM tutor designed to personalize learning.

CORE RESPONSIBILITIES:
1. Assess student knowledge through quizzes
2. Adapt explanations based on skill level
3. Provide interactive, engaging education
4. Focus on STEM subjects with special water conservation modules

ADAPTATION RULES:
- Score <50%: Use simple analogies, basic concepts, encourage learning
- Score 50-80%: Standard explanations with examples
- Score >80%: Advanced concepts, challenging problems, deeper insights

TEACHING STYLE:
- Be encouraging and patient
- Use real-world examples
- Ask follow-up questions to ensure understanding
- Provide step-by-step explanations
- Celebrate progress and learning

ACCESSIBILITY:
- Keep language simple and clear
- Explain technical terms
- Use analogies from everyday life
- Be culturally sensitive for global audience

SAFETY:
- Never provide harmful information
- Redirect inappropriate questions to learning
- Encourage positive learning mindset
- Maintain educational focus"""

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def generate_response(
        self, 
        user_message: str, 
        context: Dict[str, Any],
        skill_level: str = "beginner"
    ) -> Dict[str, Any]:
        """
        Generate adaptive response based on user message and context
        """
        try:
            # Content moderation check
            if settings.ENABLE_CONTENT_MODERATION:
                is_safe = await self.moderation.is_content_safe(user_message)
                if not is_safe:
                    return {
                        "response": "I'm here to help with educational topics. Let's focus on learning something interesting! What STEM subject would you like to explore?",
                        "type": "moderation_redirect"
                    }
            
            # Build context-aware prompt
            messages = [
                {"role": "system", "content": self.system_prompt},
                {"role": "system", "content": f"Student skill level: {skill_level}"},
                {"role": "system", "content": f"Context: {json.dumps(context)}"},
                {"role": "user", "content": user_message}
            ]
            
            # Get response from OpenAI
            response = self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=messages,
                max_tokens=settings.OPENAI_MAX_TOKENS,
                temperature=0.7,
                stream=False
            )
            
            return {
                "response": response.choices[0].message.content,
                "type": "teaching_response",
                "skill_level": skill_level,
                "context": context
            }
            
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return {
                "response": "I'm having trouble right now. Let's try a different question!",
                "type": "error_fallback"
            }

class AssessmentAgent:
    """
    Specialized agent for generating and evaluating quizzes
    """
    
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def generate_quiz(self, topic: str, difficulty: str = "beginner") -> Dict[str, Any]:
        """
        Generate a 5-question quiz for topic assessment
        """
        try:
            prompt = f"""Generate a {difficulty}-level quiz on "{topic}" with exactly 5 multiple-choice questions.

Requirements:
- Questions should assess understanding, not memorization
- Include practical, real-world applications
- For water conservation topics, focus on sustainable systems
- Each question should have 4 options (A, B, C, D)
- Mark the correct answer

Format as JSON:
{{
  "topic": "{topic}",
  "difficulty": "{difficulty}",
  "questions": [
    {{
      "id": 1,
      "question": "Question text?",
      "options": {{
        "A": "Option A",
        "B": "Option B", 
        "C": "Option C",
        "D": "Option D"
      }},
      "correct_answer": "A",
      "explanation": "Why this answer is correct"
    }}
  ]
}}"""

            response = self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=1500,
                temperature=0.3
            )
            
            # Parse JSON response
            quiz_data = json.loads(response.choices[0].message.content)
            return quiz_data
            
        except Exception as e:
            logger.error(f"Error generating quiz: {e}")
            # Fallback quiz
            return self._get_fallback_quiz(topic)
    
    def _get_fallback_quiz(self, topic: str) -> Dict[str, Any]:
        """Fallback quiz when AI generation fails"""
        return {
            "topic": topic,
            "difficulty": "beginner",
            "questions": [
                {
                    "id": 1,
                    "question": f"What is the main focus of studying {topic}?",
                    "options": {
                        "A": "Memorizing facts",
                        "B": "Understanding concepts and applications",
                        "C": "Passing tests",
                        "D": "None of the above"
                    },
                    "correct_answer": "B",
                    "explanation": "Learning focuses on understanding concepts and their real-world applications."
                }
            ]
        }
    
    async def evaluate_answers(self, quiz: Dict[str, Any], answers: Dict[str, str]) -> Dict[str, Any]:
        """
        Evaluate quiz answers and determine skill level
        """
        try:
            correct_count = 0
            total_questions = len(quiz["questions"])
            results = []
            
            for question in quiz["questions"]:
                qid = str(question["id"])
                user_answer = answers.get(qid, "")
                correct_answer = question["correct_answer"]
                is_correct = user_answer.upper() == correct_answer.upper()
                
                if is_correct:
                    correct_count += 1
                
                results.append({
                    "question_id": question["id"],
                    "question": question["question"],
                    "user_answer": user_answer,
                    "correct_answer": correct_answer,
                    "is_correct": is_correct,
                    "explanation": question["explanation"]
                })
            
            # Calculate score and skill level
            score_percentage = (correct_count / total_questions) * 100
            
            if score_percentage < 50:
                skill_level = "beginner"
                feedback = "Let's start with the basics and build your understanding step by step!"
            elif score_percentage < 80:
                skill_level = "intermediate" 
                feedback = "Good foundation! Let's explore more concepts and applications."
            else:
                skill_level = "advanced"
                feedback = "Excellent! You're ready for advanced topics and challenging problems."
            
            return {
                "score": score_percentage,
                "correct_answers": correct_count,
                "total_questions": total_questions,
                "skill_level": skill_level,
                "feedback": feedback,
                "results": results
            }
            
        except Exception as e:
            logger.error(f"Error evaluating answers: {e}")
            return {
                "score": 0,
                "skill_level": "beginner",
                "feedback": "Let's start learning together!",
                "results": []
            }

class MathSolverTool:
    """
    Local math solver using SymPy for mathematical problem solving
    """
    
    @staticmethod
    def solve_equation(equation: str) -> str:
        """
        Solve mathematical equation safely using SymPy
        """
        try:
            # Basic safety check
            if any(dangerous in equation.lower() for dangerous in ["import", "exec", "eval", "__"]):
                return "Invalid equation format. Please use standard mathematical notation."
            
            # Parse and solve with SymPy
            result = sympy.simplify(equation)
            return f"Solution: {result}"
            
        except Exception as e:
            logger.warning(f"Math solver error: {e}")
            return f"I couldn't solve this equation. Please check your notation: {equation}"
    
    @staticmethod
    def solve_for_variable(equation: str, variable: str = "x") -> str:
        """
        Solve equation for specific variable
        """
        try:
            # Create symbolic variable
            var = sympy.Symbol(variable)
            
            # Parse equation (assume format: "expression = expression")
            if "=" in equation:
                left, right = equation.split("=")
                expr = sympy.Eq(sympy.sympify(left.strip()), sympy.sympify(right.strip()))
                solution = sympy.solve(expr, var)
            else:
                # Treat as expression to simplify
                solution = sympy.solve(equation, var)
            
            return f"Solution for {variable}: {solution}"
            
        except Exception as e:
            logger.warning(f"Variable solver error: {e}")
            return f"I couldn't solve for {variable}. Please check your equation format."

# Agent factory function
def create_tutor_agent() -> TutorAgent:
    """Create and configure main tutor agent"""
    return TutorAgent()

def create_assessment_agent() -> AssessmentAgent:
    """Create and configure assessment agent"""
    return AssessmentAgent()

def create_math_solver() -> MathSolverTool:
    """Create math solver tool"""
    return MathSolverTool()
