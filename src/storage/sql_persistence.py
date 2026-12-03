"""Abstract SQL persistence contract for atomic read/write transactions."""

from abc import ABC, abstractmethod
from typing import Any, ContextManager


class SQLPersistenceAdapter(ABC):
    """Abstract base class defining atomic SQL persistence boundaries."""

    @abstractmethod
    def atomic_write(self) -> ContextManager[Any]:
        """Return a context manager yielding a writable session that commits or rolls back."""

    @abstractmethod
    def atomic_read(self) -> ContextManager[Any]:
        """Return a context manager yielding a read-only session with cleanup."""
