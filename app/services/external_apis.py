"""
External API integrations for TutorBot
"""
import logging
import aiohttp
from typing import Dict, List, Optional, Any

from app.core.config import settings

logger = logging.getLogger(__name__)

class WikipediaService:
    """
    Wikipedia API integration for educational content
    """
    
    def __init__(self):
        self.base_url = settings.WIKIPEDIA_API_URL
        self.session = None
    
    async def search_topic(self, topic: str, limit: int = 3) -> List[Dict[str, Any]]:
        """
        Search Wikipedia for educational content on a topic
        """
        try:
            if not self.session:
                self.session = aiohttp.ClientSession()
            
            # Wikipedia API search endpoint
            search_url = f"{self.base_url}/page/summary/{topic}"
            
            async with self.session.get(search_url) as response:
                if response.status == 200:
                    data = await response.json()
                    return [{
                        "title": data.get("title", topic),
                        "summary": data.get("extract", "No summary available"),
                        "url": data.get("content_urls", {}).get("desktop", {}).get("page", "")
                    }]
                else:
                    logger.warning(f"Wikipedia API error: {response.status}")
                    return []
        
        except Exception as e:
            logger.error(f"Wikipedia search error: {e}")
            return []
    
    async def get_summary(self, title: str) -> Optional[str]:
        """
        Get summary for a specific Wikipedia article
        """
        try:
            if not self.session:
                self.session = aiohttp.ClientSession()
            
            summary_url = f"{self.base_url}/page/summary/{title}"
            
            async with self.session.get(summary_url) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get("extract", "No summary available")
                else:
                    return None
        
        except Exception as e:
            logger.error(f"Wikipedia summary error: {e}")
            return None
    
    async def close(self):
        """Close the HTTP session"""
        if self.session:
            await self.session.close()

class KhanAcademyService:
    """
    Khan Academy API integration (if available)
    """
    
    def __init__(self):
        self.api_key = settings.KHAN_ACADEMY_API_KEY
        self.base_url = "https://www.khanacademy.org/api/v1"
        self.session = None
    
    async def get_topic_content(self, topic: str) -> List[Dict[str, Any]]:
        """
        Get educational content from Khan Academy
        """
        if not self.api_key:
            logger.info("Khan Academy API key not configured")
            return []
        
        try:
            if not self.session:
                self.session = aiohttp.ClientSession()
            
            # This is a placeholder - actual Khan Academy API may have different endpoints
            search_url = f"{self.base_url}/topic/{topic}"
            headers = {"Authorization": f"Bearer {self.api_key}"}
            
            async with self.session.get(search_url, headers=headers) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get("content", [])
                else:
                    logger.warning(f"Khan Academy API error: {response.status}")
                    return []
        
        except Exception as e:
            logger.error(f"Khan Academy API error: {e}")
            return []
    
    async def close(self):
        """Close the HTTP session"""
        if self.session:
            await self.session.close()

# Example usage functions
async def get_educational_context(topic: str) -> Dict[str, Any]:
    """
    Get educational context from multiple sources
    """
    wikipedia = WikipediaService()
    khan_academy = KhanAcademyService()
    
    try:
        # Get Wikipedia summary
        wiki_content = await wikipedia.search_topic(topic)
        
        # Get Khan Academy content (if available)
        khan_content = await khan_academy.get_topic_content(topic)
        
        return {
            "topic": topic,
            "wikipedia": wiki_content,
            "khan_academy": khan_content,
            "sources": ["wikipedia"] + (["khan_academy"] if khan_content else [])
        }
    
    finally:
        await wikipedia.close()
        await khan_academy.close()
