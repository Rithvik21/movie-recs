import os, time, json
from typing import Optional
try:
    import redis
except Exception:
    redis = None

class InMemoryCache:
    def __init__(self, ttl_seconds: int = 600):
        self.ttl = ttl_seconds
        self._store = {}

    def make_key(self, *parts):
        return "|".join(str(p) for p in parts)

    def get(self, key: str) -> Optional[str]:
        now = time.time()
        val = self._store.get(key)
        if not val:
            return None
        payload, exp = val
        if exp < now:
            del self._store[key]
            return None
        return payload

    def set(self, key: str, value: str):
        self._store[key] = (value, time.time() + self.ttl)

class RedisCache:
    def __init__(self, url: str, ttl_seconds: int = 600):
        self.ttl = ttl_seconds
        self.client = redis.Redis.from_url(url)

    def make_key(self, *parts):
        return "|".join(str(p) for p in parts)

    def get(self, key: str) -> Optional[str]:
        v = self.client.get(key)
        return v.decode() if v else None

    def set(self, key: str, value: str):
        self.client.setex(key, self.ttl, value)

def build_cache():
    url = os.getenv("REDIS_URL")
    ttl = int(os.getenv("CACHE_TTL", "600"))
    if url and redis is not None:
        try:
            _ = redis.Redis.from_url(url).ping()
            return RedisCache(url, ttl_seconds=ttl)
        except Exception:
            pass
    return InMemoryCache(ttl_seconds=ttl)
