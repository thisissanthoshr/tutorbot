"""
Content moderation service using OpenAI
"""
import logging
from openai import OpenAI
from typing import bool

from app.core.config import settings

logger = logging.getLogger(__name__)

class ContentModerationService:
    """
    Content moderation using OpenAI's moderation API
    """
    
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
    
    async def is_content_safe(self, text: str) -> bool:
        """
        Check if content is safe using OpenAI moderation API
        """
        try:
            if not settings.ENABLE_CONTENT_MODERATION:
                return True
            
            response = self.client.moderations.create(input=text)
            
            # Check if content is flagged
            moderation_result = response.results[0]
            is_flagged = moderation_result.flagged
            
            if is_flagged:
                logger.warning(f"Content flagged by moderation: {moderation_result.categories}")
                return False
            
            return True
        
        except Exception as e:
            logger.error(f"Content moderation error: {e}")
            # Default to safe if moderation fails
            return True
    
    async def get_moderation_details(self, text: str) -> dict:
        """
        Get detailed moderation results
        """
        try:
            response = self.client.moderations.create(input=text)
            moderation_result = response.results[0]
            
            return {
                "flagged": moderation_result.flagged,
                "categories": dict(moderation_result.categories),
                "category_scores": dict(moderation_result.category_scores)
            }
        
        except Exception as e:
            logger.error(f"Moderation details error: {e}")
            return {
                "flagged": False,
                "categories": {},
                "category_scores": {}
            }
