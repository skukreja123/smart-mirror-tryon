"""Builds the application. The only place where concrete classes are chosen."""

import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.error_handlers import register_error_handlers
from app.api.routes import router
from app.core.config import Settings
from app.domain.ports import SessionStore, TryOnProvider
from app.infrastructure.json_garment_repository import JsonGarmentRepository
from app.infrastructure.memory_session_store import MemorySessionStore
from app.infrastructure.try_on.factory import create_try_on_provider
from app.services.fitting_service import FittingService

CLEAN_UP_EVERY_SECONDS = 15


def create_app(settings: Settings | None = None, provider: TryOnProvider | None = None) -> FastAPI:
    """Tests pass their own settings and provider. Normal runs pass nothing."""
    settings = settings or Settings()
    provider = provider or create_try_on_provider(settings)
    sessions = MemorySessionStore(settings.session_idle_seconds)

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        clean_up = asyncio.create_task(_delete_idle_sessions_forever(sessions))
        yield
        clean_up.cancel()
        if hasattr(provider, "close"):
            await provider.close()

    app = FastAPI(title="Smart Mirror Try-On", lifespan=lifespan)
    app.state.provider_name = provider.name
    app.state.sample_person_file = settings.sample_person_file if settings.sample_person else None
    app.state.fitting_service = FittingService(
        garments=JsonGarmentRepository(settings.catalogue_file, settings.garment_images_dir),
        sessions=sessions,
        provider=provider,
        max_try_ons_per_session=settings.max_try_ons_per_session,
    )

    register_error_handlers(app)
    app.mount("/api/garment-images", StaticFiles(directory=settings.garment_images_dir))
    app.include_router(router)

    # On the shop's PC the backend also serves the built frontend.
    if settings.frontend_dist_dir.is_dir():
        app.mount("/", StaticFiles(directory=settings.frontend_dist_dir, html=True))
    return app


async def _delete_idle_sessions_forever(sessions: SessionStore) -> None:
    while True:
        await asyncio.sleep(CLEAN_UP_EVERY_SECONDS)
        sessions.delete_idle()
