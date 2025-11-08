"""
Chat and Learning API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from slowapi import Limiter
from slowapi.util import get_remote_address
from pydantic import BaseModel
from typing import Dict, Any, Optional
import logging

from app.agents.tutor_agents import create_tutor_agent, create_math_solver
from app.core.auth import get_current_user
from app.core.database import get_db
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)
router = APIRouter()
limiter = Limiter(key_func=get_remote_address)

# Request/Response models
class ChatQuery(BaseModel):
    topic: str
    message: str
    skill_level: Optional[str] = "beginner"
    context: Optional[Dict[str, Any]] = {}

class ChatResponse(BaseModel):
    response: str
    type: str
    skill_level: str
    suggestions: Optional[list] = []

class MathQuery(BaseModel):
    equation: str
    variable: Optional[str] = "x"

@router.post("/query", response_model=ChatResponse)
@limiter.limit("10/minute")
async def handle_query(
    query: ChatQuery,
    request,  # Required for rate limiting
    current_user: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Handle user learning query with adaptive response
    """
    try:
        # Create tutor agent
        tutor = create_tutor_agent()
        
        # Generate adaptive response
        result = await tutor.generate_response(
            user_message=query.message,
            context=query.context or {},
            skill_level=query.skill_level or "beginner"
        )
        
        # Add learning suggestions based on topic
        suggestions = _generate_suggestions(query.topic, query.skill_level)
        
        return ChatResponse(
            response=result["response"],
            type=result["type"],
            skill_level=result.get("skill_level", query.skill_level),
            suggestions=suggestions
        )
        
    except Exception as e:
        logger.error(f"Error handling chat query: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="I'm having trouble right now. Please try again!"
        )

@router.post("/math/solve")
@limiter.limit("20/minute") 
async def solve_math_problem(
    query: MathQuery,
    request,  # Required for rate limiting
    current_user: str = Depends(get_current_user)
):
    """
    Solve mathematical equations using SymPy
    """
    try:
        math_solver = create_math_solver()
        
        if query.variable and query.variable != "x":
            result = math_solver.solve_for_variable(query.equation, query.variable)
        else:
            result = math_solver.solve_equation(query.equation)
        
        return {
            "equation": query.equation,
            "solution": result,
            "variable": query.variable
        }
        
    except Exception as e:
        logger.error(f"Error solving math problem: {e}")
        return {
            "equation": query.equation,
            "solution": "I couldn't solve this equation. Please check your notation.",
            "error": str(e)
        }

@router.get("/topics")
async def get_available_topics():
    """
    Get list of available learning topics
    """
    return {
        "stem_topics": [
            {
                "id": "algebra",
                "name": "Algebra",
                "description": "Linear equations, quadratic functions, and algebraic thinking",
                "difficulty_levels": ["beginner", "intermediate", "advanced"]
            },
            {
                "id": "geometry", 
                "name": "Geometry",
                "description": "Shapes, angles, area, volume, and spatial reasoning",
                "difficulty_levels": ["beginner", "intermediate", "advanced"]
            },
            {
                "id": "physics",
                "name": "Physics", 
                "description": "Motion, forces, energy, and the laws of nature",
                "difficulty_levels": ["beginner", "intermediate", "advanced"]
            },
            {
                "id": "chemistry",
                "name": "Chemistry",
                "description": "Atoms, molecules, reactions, and matter",
                "difficulty_levels": ["beginner", "intermediate", "advanced"]
            },
            {
                "id": "biology",
                "name": "Biology",
                "description": "Living organisms, ecosystems, and life processes",
                "difficulty_levels": ["beginner", "intermediate", "advanced"]
            },
            {
                "id": "water_conservation",
                "name": "Water Conservation",
                "description": "Sustainable water systems, IoT applications, and environmental science",
                "difficulty_levels": ["beginner", "intermediate", "advanced"]
            },
            {
                "id": "programming",
                "name": "Programming Basics",
                "description": "Computational thinking and basic programming concepts",
                "difficulty_levels": ["beginner", "intermediate", "advanced"]
            }
        ]
    }

@router.get("/hints/{topic}")
async def get_topic_hints(topic: str, skill_level: str = "beginner"):
    """
    Get helpful hints and tips for a specific topic
    """
    hints_db = {
        "algebra": {
            "beginner": [
                "Start with simple equations like x + 5 = 10",
                "Remember: what you do to one side, do to the other",
                "Use substitution to check your answers"
            ],
            "intermediate": [
                "Factor common terms first",
                "Complete the square for quadratic equations", 
                "Graph functions to visualize solutions"
            ],
            "advanced": [
                "Consider domain and range restrictions",
                "Use multiple solution methods to verify",
                "Apply algebra to real-world problems"
            ]
        },
        "water_conservation": {
            "beginner": [
                "Water is essential for all life on Earth",
                "Simple actions like turning off taps save water",
                "Learn about the water cycle"
            ],
            "intermediate": [
                "Understand watershed management",
                "Explore rainwater harvesting systems",
                "Study water treatment processes"
            ],
            "advanced": [
                "Design smart irrigation systems",
                "Analyze water usage data with IoT sensors",
                "Model sustainable water distribution networks"
            ]
        }
    }
    
    topic_hints = hints_db.get(topic, {})
    level_hints = topic_hints.get(skill_level, ["Keep practicing and asking questions!"])
    
    return {
        "topic": topic,
        "skill_level": skill_level,
        "hints": level_hints
    }

def _generate_suggestions(topic: str, skill_level: str) -> list:
    """Generate learning suggestions based on topic and skill level"""
    base_suggestions = [
        "Try asking 'Can you explain this with an example?'",
        "Request a practice problem: 'Give me a problem to solve'",
        "Ask for applications: 'How is this used in real life?'"
    ]
    
    if topic.lower() == "water_conservation":
        base_suggestions.extend([
            "Ask about 'How do smart water systems work?'",
            "Explore 'What are the biggest water challenges?'",
            "Learn about 'How can technology help save water?'"
        ])
    
    if skill_level == "advanced":
        base_suggestions.extend([
            "Request challenging problems",
            "Ask about research applications",
            "Explore interdisciplinary connections"
        ])
    
    return base_suggestions[:5]  # Return top 5 suggestions
