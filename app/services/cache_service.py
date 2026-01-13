import json
from datetime import datetime, timedelta
from config import Config

class CacheService:
    """Simple in-memory cache service"""
    
    def __init__(self):
        self.cache = {}
        self.timeout = Config.CACHE_DEFAULT_TIMEOUT
    
    def get(self, key):
        """Get value from cache"""
        if key in self.cache:
            data, expiry = self.cache[key]
            if datetime.now() < expiry:
                return data
            else:
                del self.cache[key]
        return None
    
    def set(self, key, value, timeout=None):
        """Set value in cache"""
        timeout = timeout or self.timeout
        expiry = datetime.now() + timedelta(seconds=timeout)
        self.cache[key] = (value, expiry)
    
    def delete(self, key):
        """Delete value from cache"""
        if key in self.cache:
            del self.cache[key]
    
    def clear(self):
        """Clear all cache"""
        self.cache.clear()

# Global cache instance
cache = CacheService()