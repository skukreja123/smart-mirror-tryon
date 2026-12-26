"""The interfaces the business logic depends on.

The services use these and never a concrete class. That is why the JSON file
can become PostgreSQL, or FASHN can become your own GPU, without touching them.
"""

from typing import Protocol

from app.domain.models import Garment, Session


class GarmentRepository(Protocol):
    def list_all(self) -> list[Garment]: ...

    def get(self, garment_id: str) -> Garment:
        """Raise GarmentNotFound if there is no such garment."""
        ...

    def read_image(self, garment: Garment) -> bytes: ...


class SessionStore(Protocol):
    def create(self, photo: bytes) -> Session: ...

    def get(self, session_id: str) -> Session:
        """Return the session and mark it active. Raise SessionNotFound if gone."""
        ...

    def delete(self, session_id: str) -> None: ...

    def delete_idle(self) -> int:
        """Delete sessions nobody is using. Return how many were deleted."""
        ...


class TryOnProvider(Protocol):
    """Anything that can draw a garment on a person."""

    name: str

    async def generate(self, photo: bytes, garment: Garment, garment_image: bytes) -> bytes:
        """Return a JPEG. Raise PersonNotVisible, AiBusy or TryOnFailed on failure."""
        ...
