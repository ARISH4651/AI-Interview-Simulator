"""
Redis Cache Service for session management and caching
"""
import redis.asyncio as redis
from typing import Optional, Any
import json
from datetime import timedelta
from app.core.config import settings

class RedisService:
    """Redis cache service singleton"""
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(RedisService, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if not self._initialized:
            self._init_redis()
            self._initialized = True
    
    def _init_redis(self):
        """Initialize Redis connection"""
        print("Initializing Redis...")
        
        self.redis_client = redis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True
        )
        
        print("✅ Redis initialized successfully")
    
    async def ping(self) -> bool:
        """Check Redis connection"""
        try:
            await self.redis_client.ping()
            return True
        except Exception as e:
            print(f"Redis ping failed: {e}")
            return False
    
    # Cache Operations
    async def get(self, key: str) -> Optional[str]:
        """Get value from cache"""
        try:
            return await self.redis_client.get(key)
        except Exception as e:
            print(f"Redis GET error: {e}")
            return None
    
    async def set(
        self, 
        key: str, 
        value: str, 
        ttl: Optional[int] = None
    ) -> bool:
        """Set value in cache with optional TTL"""
        try:
            if ttl:
                await self.redis_client.setex(key, ttl, value)
            else:
                await self.redis_client.set(key, value)
            return True
        except Exception as e:
            print(f"Redis SET error: {e}")
            return False
    
    async def delete(self, key: str) -> bool:
        """Delete key from cache"""
        try:
            await self.redis_client.delete(key)
            return True
        except Exception as e:
            print(f"Redis DELETE error: {e}")
            return False
    
    async def exists(self, key: str) -> bool:
        """Check if key exists"""
        try:
            return await self.redis_client.exists(key) > 0
        except Exception as e:
            print(f"Redis EXISTS error: {e}")
            return False
    
    # JSON Operations
    async def get_json(self, key: str) -> Optional[dict]:
        """Get JSON value from cache"""
        value = await self.get(key)
        if value:
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return None
        return None
    
    async def set_json(
        self, 
        key: str, 
        value: dict, 
        ttl: Optional[int] = None
    ) -> bool:
        """Set JSON value in cache"""
        try:
            json_str = json.dumps(value)
            return await self.set(key, json_str, ttl)
        except Exception as e:
            print(f"Redis SET JSON error: {e}")
            return False
    
    # Session Management
    async def create_session(
        self, 
        user_id: str, 
        session_data: dict, 
        ttl: Optional[int] = None
    ) -> str:
        """Create user session"""
        session_key = f"session:{user_id}"
        ttl = ttl or settings.REDIS_SESSION_TTL
        await self.set_json(session_key, session_data, ttl)
        return session_key
    
    async def get_session(self, user_id: str) -> Optional[dict]:
        """Get user session"""
        session_key = f"session:{user_id}"
        return await self.get_json(session_key)
    
    async def delete_session(self, user_id: str) -> bool:
        """Delete user session"""
        session_key = f"session:{user_id}"
        return await self.delete(session_key)
    
    async def extend_session(self, user_id: str, ttl: int) -> bool:
        """Extend session TTL"""
        session_key = f"session:{user_id}"
        try:
            await self.redis_client.expire(session_key, ttl)
            return True
        except Exception as e:
            print(f"Redis EXPIRE error: {e}")
            return False
    
    # Rate Limiting
    async def check_rate_limit(
        self, 
        user_id: str, 
        action: str, 
        limit: int, 
        window: int = 60
    ) -> tuple[bool, int]:
        """
        Check rate limit for user action
        Returns: (allowed: bool, remaining: int)
        """
        key = f"ratelimit:{user_id}:{action}"
        try:
            current = await self.redis_client.get(key)
            
            if current is None:
                # First request in window
                await self.redis_client.setex(key, window, "1")
                return True, limit - 1
            
            count = int(current)
            if count >= limit:
                return False, 0
            
            # Increment counter
            await self.redis_client.incr(key)
            return True, limit - count - 1
            
        except Exception as e:
            print(f"Redis rate limit error: {e}")
            return True, limit  # Fail open
    
    # Interview Session Cache
    async def cache_interview_state(
        self, 
        interview_id: str, 
        state: dict
    ) -> bool:
        """Cache active interview state"""
        key = f"interview:{interview_id}"
        return await self.set_json(key, state, ttl=3600)  # 1 hour
    
    async def get_interview_state(self, interview_id: str) -> Optional[dict]:
        """Get cached interview state"""
        key = f"interview:{interview_id}"
        return await self.get_json(key)
    
    async def clear_interview_state(self, interview_id: str) -> bool:
        """Clear interview cache"""
        key = f"interview:{interview_id}"
        return await self.delete(key)
    
    # LLM Response Cache
    async def cache_llm_response(
        self, 
        prompt_hash: str, 
        response: str, 
        ttl: int = 86400
    ) -> bool:
        """Cache LLM response to avoid duplicate API calls"""
        key = f"llm:response:{prompt_hash}"
        return await self.set(key, response, ttl)
    
    async def get_cached_llm_response(self, prompt_hash: str) -> Optional[str]:
        """Get cached LLM response"""
        key = f"llm:response:{prompt_hash}"
        return await self.get(key)
    
    async def close(self):
        """Close Redis connection"""
        await self.redis_client.close()
        print("✅ Redis connection closed")

# Singleton instance
redis_service = RedisService()
