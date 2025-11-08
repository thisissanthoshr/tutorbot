"""
Progress tracking API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Dict, List, Optional
import logging
from datetime import datetime

from app.core.auth import get_current_user

logger = logging.getLogger(__name__)
router = APIRouter()

# Request/Response models
class SessionProgress(BaseModel):
    session_id: str
    topics_covered: List[str]
    quiz_scores: Dict[str, float]
    skill_levels: Dict[str, str]
    time_spent: int  # minutes
    questions_asked: int
    start_time: datetime
    last_activity: datetime

class ProgressSummary(BaseModel):
    total_sessions: int
    favorite_topics: List[str]
    average_score: float
    skill_improvements: Dict[str, str]
    total_time: int
    achievements: List[str]

# In-memory session storage (in production, use Redis or database)
session_data: Dict[str, Dict] = {}

@router.get("/session", response_model=SessionProgress)
async def get_session_progress(
    session_id: Optional[str] = None,
    current_user: str = Depends(get_current_user)
):
    """
    Get current session progress
    """
    try:
        # Use provided session_id or generate one
        if not session_id:
            session_id = f"session_{current_user}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Initialize session if not exists
        if session_id not in session_data:
            session_data[session_id] = {
                "session_id": session_id,
                "user_id": current_user,
                "topics_covered": [],
                "quiz_scores": {},
                "skill_levels": {},
                "time_spent": 0,
                "questions_asked": 0,
                "start_time": datetime.now(),
                "last_activity": datetime.now()
            }
        
        progress = session_data[session_id]
        
        return SessionProgress(
            session_id=progress["session_id"],
            topics_covered=progress["topics_covered"],
            quiz_scores=progress["quiz_scores"],
            skill_levels=progress["skill_levels"],
            time_spent=progress["time_spent"],
            questions_asked=progress["questions_asked"],
            start_time=progress["start_time"],
            last_activity=progress["last_activity"]
        )
        
    except Exception as e:
        logger.error(f"Error getting session progress: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to retrieve session progress"
        )

@router.post("/session/update")
async def update_session_progress(
    session_id: str,
    topic: Optional[str] = None,
    quiz_score: Optional[float] = None,
    skill_level: Optional[str] = None,
    questions_increment: int = 0,
    current_user: str = Depends(get_current_user)
):
    """
    Update session progress
    """
    try:
        if session_id not in session_data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
        progress = session_data[session_id]
        
        # Update topic coverage
        if topic and topic not in progress["topics_covered"]:
            progress["topics_covered"].append(topic)
        
        # Update quiz scores
        if topic and quiz_score is not None:
            progress["quiz_scores"][topic] = quiz_score
        
        # Update skill levels
        if topic and skill_level:
            progress["skill_levels"][topic] = skill_level
        
        # Update question count
        progress["questions_asked"] += questions_increment
        
        # Update time and last activity
        time_diff = (datetime.now() - progress["last_activity"]).seconds // 60
        progress["time_spent"] += time_diff
        progress["last_activity"] = datetime.now()
        
        return {"status": "updated", "session_id": session_id}
        
    except Exception as e:
        logger.error(f"Error updating session progress: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to update session progress"
        )

@router.get("/summary", response_model=ProgressSummary)
async def get_progress_summary(
    current_user: str = Depends(get_current_user)
):
    """
    Get learning progress summary for user
    """
    try:
        # Filter sessions for current user
        user_sessions = [
            session for session in session_data.values() 
            if session.get("user_id") == current_user
        ]
        
        if not user_sessions:
            return ProgressSummary(
                total_sessions=0,
                favorite_topics=[],
                average_score=0.0,
                skill_improvements={},
                total_time=0,
                achievements=[]
            )
        
        # Calculate summary statistics
        total_sessions = len(user_sessions)
        all_topics = []
        all_scores = []
        total_time = 0
        skill_levels = {}
        
        for session in user_sessions:
            all_topics.extend(session.get("topics_covered", []))
            all_scores.extend(session.get("quiz_scores", {}).values())
            total_time += session.get("time_spent", 0)
            skill_levels.update(session.get("skill_levels", {}))
        
        # Find favorite topics (most frequently covered)
        topic_counts = {}
        for topic in all_topics:
            topic_counts[topic] = topic_counts.get(topic, 0) + 1
        
        favorite_topics = sorted(topic_counts.keys(), 
                               key=lambda x: topic_counts[x], 
                               reverse=True)[:3]
        
        # Calculate average score
        average_score = sum(all_scores) / len(all_scores) if all_scores else 0.0
        
        # Generate achievements
        achievements = []
        if total_sessions >= 5:
            achievements.append("Dedicated Learner - 5+ sessions completed")
        if average_score >= 80:
            achievements.append("High Achiever - 80%+ average score")
        if total_time >= 60:
            achievements.append("Study Champion - 1+ hour of learning")
        if len(set(all_topics)) >= 3:
            achievements.append("Multi-Subject Explorer - 3+ topics covered")
        
        return ProgressSummary(
            total_sessions=total_sessions,
            favorite_topics=favorite_topics,
            average_score=round(average_score, 1),
            skill_improvements=skill_levels,
            total_time=total_time,
            achievements=achievements
        )
        
    except Exception as e:
        logger.error(f"Error getting progress summary: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to retrieve progress summary"
        )

@router.delete("/session/{session_id}")
async def clear_session(
    session_id: str,
    current_user: str = Depends(get_current_user)
):
    """
    Clear specific session data (privacy compliance)
    """
    try:
        if session_id in session_data:
            # Verify ownership
            if session_data[session_id].get("user_id") == current_user:
                del session_data[session_id]
                return {"status": "deleted", "session_id": session_id}
            else:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Not authorized to delete this session"
                )
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Session not found"
            )
        
    except Exception as e:
        logger.error(f"Error clearing session: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to clear session data"
        )

@router.get("/achievements")
async def get_available_achievements():
    """
    Get list of all possible achievements
    """
    return {
        "achievements": [
            {
                "id": "first_session",
                "name": "Getting Started",
                "description": "Complete your first learning session",
                "icon": "🎯"
            },
            {
                "id": "dedicated_learner",
                "name": "Dedicated Learner", 
                "description": "Complete 5 or more learning sessions",
                "icon": "📚"
            },
            {
                "id": "high_achiever",
                "name": "High Achiever",
                "description": "Maintain 80%+ average quiz score",
                "icon": "⭐"
            },
            {
                "id": "study_champion",
                "name": "Study Champion",
                "description": "Spend 1+ hour learning",
                "icon": "🏆"
            },
            {
                "id": "multi_subject",
                "name": "Multi-Subject Explorer",
                "description": "Learn about 3+ different topics",
                "icon": "🌟"
            },
            {
                "id": "quiz_master",
                "name": "Quiz Master",
                "description": "Score 100% on any quiz",
                "icon": "💯"
            },
            {
                "id": "curious_mind",
                "name": "Curious Mind",
                "description": "Ask 50+ questions",
                "icon": "🤔"
            },
            {
                "id": "water_champion",
                "name": "Water Conservation Champion",
                "description": "Complete water conservation module",
                "icon": "💧"
            }
        ]
    }
