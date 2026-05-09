"""Simple in-memory cache with TTL."""

import time
import threading
from typing import Any


class SimpleCache:
    """Thread-safe in-memory cache with TTL support."""

    def __init__(self, default_ttl: int = 300):
        self._store: dict[str, tuple[Any, float]] = {}
        self._lock = threading.Lock()
        self._default_ttl = default_ttl

    def get(self, key: str) -> Any | None:
        """Get value if not expired."""
        with self._lock:
            if key not in self._store:
                return None
            value, expiry = self._store[key]
            if time.time() > expiry:
                del self._store[key]
                return None
            return value

    def set(self, key: str, value: Any, ttl: int | None = None) -> None:
        """Set value with TTL."""
        ttl = ttl or self._default_ttl
        expiry = time.time() + ttl
        with self._lock:
            self._store[key] = (value, expiry)

    def delete(self, key: str) -> None:
        """Delete a key."""
        with self._lock:
            self._store.pop(key, None)

    def clear(self) -> None:
        """Clear all cached entries."""
        with self._lock:
            self._store.clear()
