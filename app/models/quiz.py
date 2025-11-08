"""
Quiz model for storing quiz templates and results
"""
from sqlalchemy import Column, String, DateTime, JSON, Integer, Float
from sqlalchemy.sql import func
from app.core.database import Base

class Quiz(Base):
    """
    Quiz template model
    """
    __tablename__ = "quizzes"
    
    id = Column(String, primary_key=True, index=True)
    topic = Column(String, index=True)
    difficulty = Column(String, index=True)
    questions = Column(JSON)  # List of questions with options and answers
    created_at = Column(DateTime(timezone=True), server_default=func.now())
