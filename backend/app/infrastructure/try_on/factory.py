"""Picks the try-on provider named in the settings.

To add a new AI: write a class with a `generate` method, then add it here.
Heavy libraries are imported only for the provider that needs them.
"""

from app.core.config import Settings
from app.domain.ports import TryOnProvider
from app.infrastructure.try_on.demo_provider import DemoTryOnProvider
from app.infrastructure.try_on.fashn_provider import FashnTryOnProvider


def create_try_on_provider(settings: Settings) -> TryOnProvider:
    match settings.try_on_provider:
        case "demo":
            return DemoTryOnProvider()
        case "huggingface":
            return _create_huggingface(settings)
        case "local":
            return _create_local(settings)
        case "fashn":
            return _create_fashn(settings)


def _create_huggingface(settings: Settings) -> TryOnProvider:
    from app.infrastructure.try_on.huggingface_provider import HuggingFaceTryOnProvider

    token = settings.huggingface_token.get_secret_value()
    return HuggingFaceTryOnProvider(settings.huggingface_space, token)


def _create_local(settings: Settings) -> TryOnProvider:
    from app.infrastructure.try_on.local_provider import LocalTryOnProvider, load_pipeline

    return LocalTryOnProvider(load_pipeline(settings.local_weights_dir), settings.local_steps)


def _create_fashn(settings: Settings) -> TryOnProvider:
    api_key = settings.fashn_api_key.get_secret_value()
    if not api_key:
        raise ValueError("TRY_ON_PROVIDER is fashn, so FASHN_API_KEY must be set in backend/.env")
    return FashnTryOnProvider(api_key=api_key, model=settings.fashn_model)
