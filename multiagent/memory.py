from typing import List, Dict, Any, Optional
from abc import ABC, abstractmethod
from datetime import datetime
import json


class Memory(ABC):
    @abstractmethod
    def add(self, content: str, metadata: Optional[Dict[str, Any]] = None):
        pass

    @abstractmethod
    def retrieve(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        pass

    @abstractmethod
    def clear(self):
        pass

    @abstractmethod
    def get_all(self) -> List[Dict[str, Any]]:
        pass


class ShortTermMemory(Memory):
    def __init__(self, max_size: int = 100):
        self.max_size = max_size
        self.memories: List[Dict[str, Any]] = []

    def add(self, content: str, metadata: Optional[Dict[str, Any]] = None):
        memory = {
            'content': content,
            'metadata': metadata or {},
            'timestamp': datetime.now().isoformat(),
            'type': 'short_term'
        }
        self.memories.append(memory)
        if len(self.memories) > self.max_size:
            self.memories = self.memories[-self.max_size:]

    def retrieve(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        query_lower = query.lower()
        results = []
        for mem in reversed(self.memories):
            if query_lower in mem['content'].lower():
                results.append(mem)
                if len(results) >= limit:
                    break
        return results

    def clear(self):
        self.memories = []

    def get_all(self) -> List[Dict[str, Any]]:
        return self.memories


class LongTermMemory(Memory):
    def __init__(self, storage_path: Optional[str] = None):
        self.storage_path = storage_path
        self.memories: List[Dict[str, Any]] = []
        self._load_from_storage()

    def _load_from_storage(self):
        if self.storage_path:
            try:
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    self.memories = json.load(f)
            except FileNotFoundError:
                self.memories = []

    def _save_to_storage(self):
        if self.storage_path:
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump(self.memories, f, indent=2)

    def add(self, content: str, metadata: Optional[Dict[str, Any]] = None):
        memory = {
            'content': content,
            'metadata': metadata or {},
            'timestamp': datetime.now().isoformat(),
            'type': 'long_term'
        }
        self.memories.append(memory)
        self._save_to_storage()

    def retrieve(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        query_lower = query.lower()
        results = []
        for mem in reversed(self.memories):
            if query_lower in mem['content'].lower():
                results.append(mem)
                if len(results) >= limit:
                    break
        return results

    def clear(self):
        self.memories = []
        self._save_to_storage()

    def get_all(self) -> List[Dict[str, Any]]:
        return self.memories


class MemoryManager:
    def __init__(self, short_term_max_size: int = 100, long_term_storage: Optional[str] = None):
        self.short_term = ShortTermMemory(max_size=short_term_max_size)
        self.long_term = LongTermMemory(storage_path=long_term_storage)

    def add_short_term(self, content: str, metadata: Optional[Dict[str, Any]] = None):
        self.short_term.add(content, metadata)

    def add_long_term(self, content: str, metadata: Optional[Dict[str, Any]] = None):
        self.long_term.add(content, metadata)

    def retrieve(self, query: str, limit: int = 5, include_long_term: bool = True) -> List[Dict[str, Any]]:
        results = self.short_term.retrieve(query, limit)
        if include_long_term and len(results) < limit:
            long_term_results = self.long_term.retrieve(query, limit - len(results))
            results.extend(long_term_results)
        return results

    def promote_to_long_term(self, query: str):
        short_term_results = self.short_term.retrieve(query, limit=10)
        for result in short_term_results:
            self.long_term.add(result['content'], result['metadata'])

    def clear_short_term(self):
        self.short_term.clear()

    def clear_all(self):
        self.short_term.clear()
        self.long_term.clear()

    def get_summary(self) -> Dict[str, Any]:
        return {
            'short_term_count': len(self.short_term.get_all()),
            'long_term_count': len(self.long_term.get_all())
        }


def create_memory_manager(storage_path: Optional[str] = None) -> MemoryManager:
    return MemoryManager(long_term_storage=storage_path)
