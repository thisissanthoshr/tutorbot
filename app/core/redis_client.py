"""
Redis client configuration (optional)
"""
import logging
from typing import Optional
import redis.asyncio as redis

from app.core.config import settings

logger = logging.getLogger(__name__)

# Global Redis client
redis_client: Optional[redis.Redis] = None

async def init_redis() -> None:
    """
    Initialize Redis connection (optional)
    """
    global redis_client
    
    if not settings.REDIS_URL:
        logger.info("Redis URL not configured, skipping Redis initialization")
        return
    
    try:
        redis_client = redis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True
        )
        
        # Test connection
        await redis_client.ping()
        logger.info("✅ Redis connected successfully")
        
    except Exception as e:
        logger.warning(f"Redis connection failed: {e}")
        redis_client = None

async def get_redis() -> Optional[redis.Redis]:
    """
    Get Redis client instance
    """
    return redis_client

async def close_redis() -> None:
    """
    Close Redis connection
    """
    global redis_client
    if redis_client:
        await redis_client.close()
        logger.info("Redis connection closed")
