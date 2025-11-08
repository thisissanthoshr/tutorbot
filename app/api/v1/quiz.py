"""
Quiz and Assessment API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from slowapi import Limiter
from slowapi.util import get_remote_address
from pydantic import BaseModel
from typing import Dict, Any, Optional
import logging

from app.agents.tutor_agents import create_assessment_agent
from app.core.auth import get_current_user
from app.core.database import get_db
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)
router = APIRouter()
limiter = Limiter(key_func=get_remote_address)

# Request/Response models
class QuizRequest(BaseModel):
    topic: str
    difficulty: Optional[str] = "beginner"

class QuizResponse(BaseModel):
    quiz_id: str
    topic: str
    difficulty: str
    questions: list

class QuizSubmission(BaseModel):
    quiz_id: str
    answers: Dict[str, str]  # question_id -> answer

class QuizResults(BaseModel):
    score: float
    correct_answers: int
    total_questions: int
    skill_level: str
    feedback: str
    results: list

@router.post("/generate", response_model=QuizResponse)
@limiter.limit("5/minute")
async def generate_quiz(
    request: QuizRequest,
    req,  # Required for rate limiting
    current_user: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Generate a new quiz for topic assessment
    """
    try:
        # Create assessment agent
        assessment_agent = create_assessment_agent()
        
        # Generate quiz
        quiz_data = await assessment_agent.generate_quiz(
            topic=request.topic,
            difficulty=request.difficulty
        )
        
        # Generate unique quiz ID
        import uuid
        quiz_id = str(uuid.uuid4())
        
        # TODO: Store quiz in cache/session for later evaluation
        # For now, we'll include quiz_id for reference
        quiz_data["quiz_id"] = quiz_id
        
        return QuizResponse(
            quiz_id=quiz_id,
            topic=quiz_data["topic"],
            difficulty=quiz_data["difficulty"],
            questions=quiz_data["questions"]
        )
        
    except Exception as e:
        logger.error(f"Error generating quiz: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to generate quiz at this time"
        )

@router.post("/submit", response_model=QuizResults)
@limiter.limit("10/minute")
async def submit_quiz(
    submission: QuizSubmission,
    request,  # Required for rate limiting
    current_user: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Submit quiz answers and get results with skill assessment
    """
    try:
        # TODO: Retrieve quiz from cache/session using quiz_id
        # For demo purposes, we'll create a sample quiz structure
        
        # Create assessment agent
        assessment_agent = create_assessment_agent()
        
        # Mock quiz structure (in production, retrieve from cache)
        sample_quiz = {
            "topic": "Sample Topic",
            "difficulty": "beginner",
            "questions": [
                {
                    "id": qid,
                    "question": f"Question {qid}",
                    "correct_answer": "A",
                    "explanation": f"Explanation for question {qid}"
                }
                for qid in submission.answers.keys()
            ]
        }
        
        # Evaluate answers
        results = await assessment_agent.evaluate_answers(
            quiz=sample_quiz,
            answers=submission.answers
        )
        
        return QuizResults(
            score=results["score"],
            correct_answers=results["correct_answers"],
            total_questions=results["total_questions"],
            skill_level=results["skill_level"],
            feedback=results["feedback"],
            results=results["results"]
        )
        
    except Exception as e:
        logger.error(f"Error evaluating quiz: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to evaluate quiz at this time"
        )

@router.get("/topics")
async def get_quiz_topics():
    """
    Get available topics for quiz generation
    """
    return {
        "topics": [
            {
                "id": "algebra_basics",
                "name": "Algebra Basics",
                "description": "Linear equations and basic algebraic concepts",
                "estimated_time": "5-10 minutes"
            },
            {
                "id": "geometry_intro",
                "name": "Introduction to Geometry", 
                "description": "Shapes, angles, and basic geometric principles",
                "estimated_time": "5-10 minutes"
            },
            {
                "id": "physics_motion",
                "name": "Physics: Motion and Forces",
                "description": "Basic concepts of motion, velocity, and forces",
                "estimated_time": "10-15 minutes"
            },
            {
                "id": "chemistry_atoms",
                "name": "Chemistry: Atoms and Molecules",
                "description": "Basic atomic structure and chemical bonding",
                "estimated_time": "10-15 minutes"
            },
            {
                "id": "water_systems",
                "name": "Water Conservation Systems",
                "description": "Sustainable water management and conservation methods",
                "estimated_time": "10-15 minutes"
            },
            {
                "id": "programming_basics",
                "name": "Programming Fundamentals",
                "description": "Basic programming concepts and logical thinking",
                "estimated_time": "15-20 minutes"
            }
        ]
    }

@router.get("/difficulty-levels")
async def get_difficulty_levels():
    """
    Get available difficulty levels for quizzes
    """
    return {
        "levels": [
            {
                "id": "beginner",
                "name": "Beginner",
                "description": "Perfect for those new to the topic",
                "target_score": "0-50%"
            },
            {
                "id": "intermediate", 
                "name": "Intermediate",
                "description": "For those with some basic knowledge",
                "target_score": "50-80%"
            },
            {
                "id": "advanced",
                "name": "Advanced", 
                "description": "Challenging questions for experienced learners",
                "target_score": "80%+"
            }
        ]
    }

@router.get("/sample/{topic}")
async def get_sample_question(topic: str, difficulty: str = "beginner"):
    """
    Get a sample question for a topic to preview quiz style
    """
    sample_questions = {
        "algebra_basics": {
            "beginner": {
                "question": "If x + 5 = 12, what is the value of x?",
                "options": {
                    "A": "7",
                    "B": "5", 
                    "C": "12",
                    "D": "17"
                },
                "explanation": "To solve x + 5 = 12, subtract 5 from both sides: x = 12 - 5 = 7"
            }
        },
        "water_systems": {
            "beginner": {
                "question": "What is the most effective way to conserve water at home?",
                "options": {
                    "A": "Taking longer showers",
                    "B": "Fixing leaky faucets",
                    "C": "Running dishwasher half-full",
                    "D": "Watering plants during the day"
                },
                "explanation": "Fixing leaky faucets prevents continuous water waste and is one of the most effective conservation methods."
            }
        }
    }
    
    topic_questions = sample_questions.get(topic, {})
    sample = topic_questions.get(difficulty, {
        "question": "This is a sample question format.",
        "options": {"A": "Option 1", "B": "Option 2", "C": "Option 3", "D": "Option 4"},
        "explanation": "This shows how questions are structured."
    })
    
    return {
        "topic": topic,
        "difficulty": difficulty,
        "sample_question": sample
    }
