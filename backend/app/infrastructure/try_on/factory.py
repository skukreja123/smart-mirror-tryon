"""Picks the try-on provider named in the settings.

To add a new AI: write a class with a `generate` method, then add it here.
"""

from app.core.config import Settings
from app.domain.ports import TryOnProvider
from app.infrastructure.try_on.demo_provider import DemoTryOnProvider
from app.infrastructure.try_on.fashn_provider import FashnTryOnProvider


def create_try_on_provider(settings: Settings) -> TryOnProvider:
    if settings.try_on_provider == "demo":
        return DemoTryOnProvider()

    api_key = settings.fashn_api_key.get_secret_value()
    if not api_key:
        raise ValueError("TRY_ON_PROVIDER is fashn, so FASHN_API_KEY must be set in backend/.env")
    return FashnTryOnProvider(api_key=api_key, model=settings.fashn_model)
