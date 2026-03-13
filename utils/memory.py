from collections import defaultdict
from typing import Any


class SimpleMemoryStore:
    MAX_PER_CATEGORY = 20
    
    def __init__(self):
        self._store: dict[str, list[str]] = defaultdict(list)
    
    def add_record(self, category: str, value: str) -> None:
        if not value or not value.strip():
            return
        
        value = value.strip()
        current = self._store.get(category, [])
        
        if value in current:
            current.remove(value)
        
        current.insert(0, value)
        
        self._store[category] = current[:self.MAX_PER_CATEGORY]
    
    def get_recent(self, category: str, limit: int = 5) -> list[str]:
        return self._store.get(category, [])[:limit]
    
    def get_all(self) -> dict[str, list[str]]:
        return dict(self._store)
    
    def clear(self) -> None:
        self._store.clear()
