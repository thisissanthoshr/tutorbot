"""
Session model for tracking learning sessions
"""
from sqlalchemy import Column, String, DateTime, JSON, Integer, Float
from sqlalchemy.sql import func
from app.core.database import Base

class LearningSession(Base):
    """
    Learning session model for progress tracking
    """
    __tablename__ = "learning_sessions"
    
    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, index=True)
    topics_covered = Column(JSON, default=list)
    quiz_scores = Column(JSON, default=dict)
    skill_levels = Column(JSON, default=dict)
    time_spent = Column(Integer, default=0)  # minutes
    questions_asked = Column(Integer, default=0)
    start_time = Column(DateTime(timezone=True), server_default=func.now())
    last_activity = Column(DateTime(timezone=True), server_default=func.now())
    
class QuizAttempt(Base):
    """
    Quiz attempt model
    """
    __tablename__ = "quiz_attempts"
    
    id = Column(String, primary_key=True, index=True)
    session_id = Column(String, index=True)
    user_id = Column(String, index=True)
    topic = Column(String)
    difficulty = Column(String)
    score = Column(Float)
    correct_answers = Column(Integer)
    total_questions = Column(Integer)
    skill_level = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
