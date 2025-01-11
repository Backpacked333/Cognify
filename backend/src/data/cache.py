import redis
import json
from typing import Optional, Dict, List
import asyncio
from datetime import datetime, timedelta
import pickle
import logging
from redis.asyncio import Redis
from ..config import Settings

logger = logging.getLogger(__name__)

class RedisCache:
    """Redis-based caching system for EEG data"""
    
    def __init__(self, settings: Optional[Settings] = None):
        self.settings = settings or Settings()
        self.redis = Redis.from_url(
            self.settings.redis_url,
            encoding="utf-8",
            decode_responses=True
        )
        self.raw_redis = Redis.from_url(
            self.settings.redis_url,
            encoding="utf-8"
        )
        
    async def store_reading(self, reading, ttl: int = 3600):
        """Store EEG reading in cache"""
        try:
            key = f"reading:{reading.id}"
            await self.raw_redis.setex(
                key,
                ttl,
                pickle.dumps(reading)
            )
        except Exception as e:
            logger.error(f"Failed to cache reading: {e}")
            
    async def store_cognitive_state(
        self,
        cognitive_state,
        ttl: int = 3600
    ):
        """Store cognitive state in cache"""
        try:
            timestamp = datetime.now().isoformat()
            key = f"cognitive_state:{timestamp}"
            await self.redis.setex(
                key,
                ttl,
                json.dumps(cognitive_state.to_dict())
            )
        except Exception as e:
            logger.error(f"Failed to cache cognitive state: {e}")
            
    async def get_recent_readings(
        self,
        duration: timedelta = timedelta(minutes=5)
    ) -> List[Dict]:
        """Get recent EEG readings from cache"""
        try:
            start_time = datetime.now() - duration
            pattern = "reading:*"
            
            # Get all reading keys
            keys = await self.raw_redis.keys(pattern)
            
            # Filter and get readings
            readings = []
            for key in keys:
                raw_data = await self.raw_redis.get(key)
                if raw_data:
                    reading = pickle.loads(raw_data)
                    if reading.timestamp >= start_time:
                        readings.append(reading)
                        
            return sorted(readings, key=lambda x: x.timestamp)
            
        except Exception as e:
            logger.error(f"Failed to get recent readings: {e}")
            return []
            
    async def get_cognitive_state_history(
        self,
        duration: timedelta = timedelta(minutes=5)
    ) -> List[Dict]:
        """Get cognitive state history from cache"""
        try:
            start_time = datetime.now() - duration
            pattern = "cognitive_state:*"
            
            # Get all state keys
            keys = await self.redis.keys(pattern)
            
            # Filter and get states
            states = []
            for key in keys:
                timestamp = datetime.fromisoformat(key.split(':')[1])
                if timestamp >= start_time:
                    state_data = await self.redis.get(key)
                    if state_data:
                        states.append({
                            'timestamp': timestamp,
                            **json.loads(state_data)
                        })
                        
            return sorted(states, key=lambda x: x['timestamp'])
            
        except Exception as e:
            logger.error(f"Failed to get cognitive state history: {e}")
            return [] 