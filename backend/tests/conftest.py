import io

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app.core.config import Settings
from app.main import create_app


class FakeProvider:
    """Counts calls, so tests can prove when the paid AI is and is not used."""

    name = "fake"

    def __init__(self) -> None:
        self.calls = 0
        self.error: Exception | None = None

    async def generate(self, photo, garment, garment_image) -> bytes:
        self.calls += 1
        if self.error:
            raise self.error
        return f"{garment.id} result".encode()


def make_photo(size=(600, 900), **save_options) -> bytes:
    output = io.BytesIO()
    Image.new("RGB", size, "grey").save(output, "JPEG", **save_options)
    return output.getvalue()


@pytest.fixture
def provider() -> FakeProvider:
    return FakeProvider()


@pytest.fixture
def client(provider):
    settings = Settings(_env_file=None, max_try_ons_per_session=2)
    with TestClient(create_app(settings, provider)) as client:
        yield client


@pytest.fixture
def session_url(client) -> str:
    response = client.post("/api/sessions", files={"photo": make_photo()})
    return f"/api/sessions/{response.json()['id']}"
