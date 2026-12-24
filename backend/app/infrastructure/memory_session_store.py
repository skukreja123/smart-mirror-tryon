"""Keeps sessions in memory, so customer photos are never written to disk."""

import secrets
import time
from collections.abc import Callable

from app.domain.errors import SessionNotFound
from app.domain.models import Session


class MemorySessionStore:
    def __init__(self, idle_seconds: float, clock: Callable[[], float] = time.monotonic) -> None:
        self._idle_seconds = idle_seconds
        self._clock = clock
        self._sessions: dict[str, Session] = {}

    def create(self, photo: bytes) -> Session:
        session = Session(id=secrets.token_urlsafe(24), photo=photo, last_active_at=self._clock())
        self._sessions[session.id] = session
        return session

    def get(self, session_id: str) -> Session:
        session = self._sessions.get(session_id)
        if session is None or self._is_idle(session):
            self.delete(session_id)
            raise SessionNotFound()
        session.last_active_at = self._clock()
        return session

    def delete(self, session_id: str) -> None:
        self._sessions.pop(session_id, None)

    def delete_idle(self) -> int:
        idle = [session.id for session in self._sessions.values() if self._is_idle(session)]
        for session_id in idle:
            self.delete(session_id)
        return len(idle)

    def _is_idle(self, session: Session) -> bool:
        return self._clock() - session.last_active_at > self._idle_seconds
