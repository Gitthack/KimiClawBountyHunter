import time
from typing import Any


class SimpleTTLCache:
    def __init__(self):
        self._store: dict[str, dict[str, Any]] = {}
    
    def set(self, key: str, value: dict, ttl_seconds: int = 300) -> None:
        expires_at = time.time() + ttl_seconds
        self._store[key] = {
            "value": value,
            "expires_at": expires_at,
        }
    
    def get(self, key: str) -> dict | None:
        self.cleanup()
        
        item = self._store.get(key)
        if not item:
            return None
        
        if time.time() > item["expires_at"]:
            self.delete(key)
            return None
        
        return item["value"]
    
    def delete(self, key: str) -> None:
        self._store.pop(key, None)
    
    def clear(self) -> None:
        self._store.clear()
    
    def cleanup(self) -> None:
        now = time.time()
        expired_keys = [
            k for k, v in self._store.items()
            if now > v["expires_at"]
        ]
        for k in expired_keys:
            self.delete(k)
