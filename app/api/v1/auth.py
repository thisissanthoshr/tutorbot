"""
Authentication API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr
from typing import Optional
import logging
from datetime import timedelta

from app.core.auth import create_access_token, verify_token
from app.core.config import settings

logger = logging.getLogger(__name__)
router = APIRouter()

# Request/Response models
class UserRegister(BaseModel):
    email: EmailStr
    age_group: Optional[str] = "adult"  # adult, teen, child
    interests: Optional[list] = []

class UserResponse(BaseModel):
    user_id: str
    email: str
    age_group: str

class Token(BaseModel):
    access_token: str
    token_type: str
    expires_in: int

@router.post("/register", response_model=UserResponse)
async def register_user(user_data: UserRegister):
    """
    Register new user (session-based, no persistent storage)
    """
    try:
        # For demo purposes, generate a session-based user ID
        import uuid
        user_id = str(uuid.uuid4())
        
        # Age verification for COPPA compliance
        if user_data.age_group == "child":
            logger.info(f"Child user registration: {user_id}")
            # In production, implement parental consent flow
        
        logger.info(f"User registered: {user_id}")
        
        return UserResponse(
            user_id=user_id,
            email=user_data.email,
            age_group=user_data.age_group
        )
        
    except Exception as e:
        logger.error(f"Registration error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Registration failed"
        )

@router.post("/token", response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    Generate access token for user session
    """
    try:
        # For demo purposes, accept any email as username
        # In production, implement proper user verification
        user_id = form_data.username  # Using email as user_id
        
        # Create access token
        access_token_expires = timedelta(hours=settings.JWT_EXPIRATION_HOURS)
        access_token = create_access_token(
            data={"sub": user_id}, 
            expires_delta=access_token_expires
        )
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "expires_in": settings.JWT_EXPIRATION_HOURS * 3600  # seconds
        }
        
    except Exception as e:
        logger.error(f"Login error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication failed",
            headers={"WWW-Authenticate": "Bearer"},
        )

@router.post("/refresh", response_model=Token)
async def refresh_access_token(current_token: str):
    """
    Refresh access token
    """
    try:
        # Verify current token
        payload = verify_token(current_token)
        user_id = payload.get("sub")
        
        # Create new token
        access_token_expires = timedelta(hours=settings.JWT_EXPIRATION_HOURS)
        access_token = create_access_token(
            data={"sub": user_id},
            expires_delta=access_token_expires
        )
        
        return {
            "access_token": access_token,
            "token_type": "bearer", 
            "expires_in": settings.JWT_EXPIRATION_HOURS * 3600
        }
        
    except Exception as e:
        logger.error(f"Token refresh error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token refresh failed",
            headers={"WWW-Authenticate": "Bearer"},
        )

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: str = Depends(verify_token)):
    """
    Get current user information
    """
    # For demo, return basic user info
    # In production, fetch from database
    return UserResponse(
        user_id=current_user,
        email=current_user,  # Using email as user_id in demo
        age_group="adult"
    )
