"""The use cases of the fitting room. This is the heart of the application."""

import asyncio

from app.domain.errors import TryOnLimitReached
from app.domain.models import Garment, Session
from app.domain.ports import GarmentRepository, SessionStore, TryOnProvider
from app.services.photo_processing import clean_photo


class FittingService:
    def __init__(
        self,
        garments: GarmentRepository,
        sessions: SessionStore,
        provider: TryOnProvider,
        max_try_ons_per_session: int,
    ) -> None:
        self._garments = garments
        self._sessions = sessions
        self._provider = provider
        self._max_try_ons = max_try_ons_per_session

    def list_garments(self) -> list[Garment]:
        return self._garments.list_all()

    async def start_session(self, raw_photo: bytes) -> Session:
        photo = await asyncio.to_thread(clean_photo, raw_photo)
        return self._sessions.create(photo)

    def end_session(self, session_id: str) -> None:
        self._sessions.delete(session_id)

    async def try_on(self, session_id: str, garment_id: str) -> bytes:
        """Return the customer wearing the garment.

        A garment already tried in this session is returned from memory, so it
        is instant and costs nothing.
        """
        session = self._sessions.get(session_id)
        garment = self._garments.get(garment_id)

        async with session.lock:
            if garment.id in session.results:
                return session.results[garment.id]

            if session.attempts >= self._max_try_ons:
                raise TryOnLimitReached()
            session.attempts += 1

            garment_image = await asyncio.to_thread(self._garments.read_image, garment)
            result = await self._provider.generate(session.photo, garment, garment_image)
            session.results[garment.id] = result
            return result
