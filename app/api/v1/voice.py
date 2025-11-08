"""
Voice interaction API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from pydantic import BaseModel
from typing import Optional
import logging

from app.core.auth import get_current_user, get_optional_user
from app.core.config import settings

logger = logging.getLogger(__name__)
router = APIRouter()

# Request/Response models
class TTSRequest(BaseModel):
    text: str
    voice: Optional[str] = "default"
    speed: Optional[float] = 1.0

class TTSResponse(BaseModel):
    audio_url: str
    duration: float
    text: str

@router.post("/tts", response_model=TTSResponse)
async def text_to_speech(
    request: TTSRequest,
    current_user: Optional[str] = Depends(get_optional_user)
):
    """
    Convert text to speech
    """
    try:
        if not settings.ENABLE_VOICE_MODE:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Voice mode is currently disabled"
            )
        
        # For demo purposes, return a mock response
        # In production, integrate with Google Cloud TTS or OpenAI TTS
        logger.info(f"TTS request for text: {request.text[:50]}...")
        
        return TTSResponse(
            audio_url="/static/audio/sample.mp3",  # Mock URL
            duration=len(request.text) * 0.1,  # Estimate: 0.1 seconds per character
            text=request.text
        )
        
    except Exception as e:
        logger.error(f"TTS error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Text-to-speech conversion failed"
        )

@router.post("/stt")
async def speech_to_text(
    audio_file: UploadFile = File(...),
    current_user: Optional[str] = Depends(get_optional_user)
):
    """
    Convert speech to text
    """
    try:
        if not settings.ENABLE_VOICE_MODE:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Voice mode is currently disabled"
            )
        
        # Validate file type
        if audio_file.content_type not in ["audio/wav", "audio/mp3", "audio/webm"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Unsupported audio format. Please use WAV, MP3, or WebM."
            )
        
        # For demo purposes, return mock transcription
        # In production, integrate with OpenAI Whisper or Google Speech-to-Text
        logger.info(f"STT request for file: {audio_file.filename}")
        
        return {
            "transcription": "This is a sample transcription of the audio file.",
            "confidence": 0.95,
            "language": "en",
            "duration": 5.0
        }
        
    except Exception as e:
        logger.error(f"STT error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Speech-to-text conversion failed"
        )

@router.get("/voice-settings")
async def get_voice_settings():
    """
    Get available voice settings and options
    """
    return {
        "enabled": settings.ENABLE_VOICE_MODE,
        "provider": settings.TTS_PROVIDER,
        "available_voices": [
            {
                "id": "default",
                "name": "Default Voice",
                "language": "en-US",
                "gender": "neutral"
            },
            {
                "id": "friendly",
                "name": "Friendly Tutor",
                "language": "en-US", 
                "gender": "female"
            },
            {
                "id": "professional",
                "name": "Professional Instructor",
                "language": "en-US",
                "gender": "male"
            }
        ],
        "supported_formats": ["audio/wav", "audio/mp3", "audio/webm"],
        "max_file_size": "10MB",
        "max_duration": "60 seconds"
    }

@router.post("/voice-chat")
async def voice_chat_session(
    audio_file: UploadFile = File(...),
    topic: Optional[str] = None,
    current_user: str = Depends(get_current_user)
):
    """
    Complete voice interaction: STT + AI Response + TTS
    """
    try:
        # Step 1: Convert speech to text
        # (In production, call actual STT service)
        transcription = "What is photosynthesis?"
        
        # Step 2: Generate AI response
        # (In production, call tutor agent)
        ai_response = "Photosynthesis is the process by which plants convert sunlight into energy using chlorophyll in their leaves."
        
        # Step 3: Convert response to speech
        # (In production, call actual TTS service)
        audio_url = "/static/audio/response.mp3"
        
        return {
            "transcription": transcription,
            "ai_response": ai_response,
            "audio_url": audio_url,
            "session_id": f"voice_session_{current_user}",
            "topic": topic or "general"
        }
        
    except Exception as e:
        logger.error(f"Voice chat error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Voice chat session failed"
        )
