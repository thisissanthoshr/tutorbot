"""
User model for session-based authentication
"""
from sqlalchemy import Column, String, DateTime, JSON, Integer
from sqlalchemy.sql import func
from app.core.database import Base

class User(Base):
    """
    User model for session-based storage (no persistent data)
    """
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    age_group = Column(String, default="adult")  # adult, teen, child
    interests = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    last_active = Column(DateTime(timezone=True), server_default=func.now())
