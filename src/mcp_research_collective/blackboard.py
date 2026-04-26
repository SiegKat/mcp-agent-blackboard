"""Thread-safe blackboard for shared agent beliefs.

A blackboard is a shared, addressable memory: any agent can `upsert` a
`Belief` keyed by name, `read` it back, or `query` for beliefs matching
a regex pattern or carrying a tag. TTLs let stale beliefs expire.

Inspired by classical AI blackboard architectures (Hayes-Roth, 1985).
"""

from __future__ import annotations

import re
import threading
import time
from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class Belief:
    key: str
    value: Any
    source: str
    confidence: float = 0.7
    ts: float = field(default_factory=time.time)
    ttl: Optional[float] = None
    tags: list[str] = field(default_factory=list)
    provenance: dict[str, Any] = field(default_factory=dict)

    def expired(self) -> bool:
        return self.ttl is not None and (time.time() - self.ts) > self.ttl

    def to_dict(self) -> dict[str, Any]:
        return self.__dict__.copy()


class Blackboard:
    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._store: dict[str, Belief] = {}

    def upsert(
        self,
        key: str,
        value: Any,
        *,
        source: str,
        confidence: float = 0.7,
        ttl: Optional[float] = None,
        tags: Optional[list[str]] = None,
        provenance: Optional[dict[str, Any]] = None,
    ) -> Belief:
        with self._lock:
            b = Belief(
                key=key,
                value=value,
                source=source,
                confidence=confidence,
                ttl=ttl,
                tags=list(tags) if tags else [],
                provenance=dict(provenance) if provenance else {},
            )
            self._store[key] = b
            return b

    def read(self, key: str) -> Optional[Belief]:
        with self._lock:
            b = self._store.get(key)
            if b is None:
                return None
            if b.expired():
                del self._store[key]
                return None
            return b

    def query(
        self, pattern: Optional[str] = None, *, tag: Optional[str] = None
    ) -> list[Belief]:
        with self._lock:
            out: list[Belief] = []
            for b in self._store.values():
                if b.expired():
                    continue
                if pattern:
                    matches_key = re.search(pattern, b.key, re.I)
                    matches_value = (
                        isinstance(b.value, str)
                        and re.search(pattern, b.value, re.I)
                    )
                    if not (matches_key or matches_value):
                        continue
                if tag and tag not in b.tags:
                    continue
                out.append(b)
            return sorted(out, key=lambda x: x.ts)

    def dump(self) -> dict[str, dict[str, Any]]:
        with self._lock:
            return {
                k: b.to_dict()
                for k, b in self._store.items()
                if not b.expired()
            }

    def clear(self) -> None:
        with self._lock:
            self._store.clear()
