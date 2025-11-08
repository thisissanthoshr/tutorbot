"""
TutorBot - Adaptive AI STEM Tutor
Main FastAPI application entry point
"""
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from contextlib import asynccontextmanager
import os
import logging
from typing import Dict, Any

from app.core.config import settings
from app.core.database import init_db
from app.api.v1 import auth, chat, quiz, voice, progress
from app.core.redis_client import init_redis
from app.middleware.error_handler import add_exception_handlers
from app.middleware.logging import setup_logging

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

# Rate limiter
limiter = Limiter(key_func=get_remote_address)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management"""
    # Startup
    logger.info("🚀 Starting TutorBot application...")
    
    # Initialize database
    await init_db()
    logger.info("✅ Database initialized")
    
    # Initialize Redis (optional)
    if settings.REDIS_URL:
        await init_redis()
        logger.info("✅ Redis initialized")
    
    logger.info("🎓 TutorBot is ready to teach!")
    
    yield
    
    # Shutdown
    logger.info("🔄 Shutting down TutorBot...")

# Create FastAPI application
app = FastAPI(
    title="TutorBot API",
    description="Adaptive AI STEM Tutor for personalized education",
    version="1.0.0",
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
    lifespan=lifespan
)

# Add rate limiting
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)

# Add exception handlers
add_exception_handlers(app)

# Health check endpoint
@app.get("/health")
async def health_check() -> Dict[str, Any]:
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "TutorBot API",
        "version": "1.0.0",
        "environment": settings.ENVIRONMENT
    }

# Welcome endpoint
@app.get("/")
async def root() -> Dict[str, str]:
    """Welcome endpoint"""
    return {
        "message": "Welcome to TutorBot - Your Adaptive AI STEM Tutor! 🎓",
        "docs": "/docs",
        "health": "/health"
    }

# Include API routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(chat.router, prefix="/api/v1/chat", tags=["Chat & Learning"])
app.include_router(quiz.router, prefix="/api/v1/quiz", tags=["Quizzes & Assessment"])
app.include_router(voice.router, prefix="/api/v1/voice", tags=["Voice Interaction"])
app.include_router(progress.router, prefix="/api/v1/progress", tags=["Progress Tracking"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )
