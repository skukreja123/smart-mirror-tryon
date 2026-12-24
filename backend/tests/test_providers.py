"""FASHN is tested against a fake server, so tests never cost credits."""

import asyncio
import base64
import io
import json

import httpx
import pytest
from PIL import Image

from app.core.config import Settings
from app.domain.errors import PersonNotVisible, TryOnFailed
from app.domain.models import Category, Garment
from app.infrastructure.try_on.demo_provider import DemoTryOnProvider
from app.infrastructure.try_on.factory import create_try_on_provider
from app.infrastructure.try_on.fashn_provider import FashnTryOnProvider
from tests.conftest import make_photo

GARMENT = Garment("tee", "Tee", Category.TOP, "White", 1000, "tee.png")


def make_cutout() -> bytes:
    output = io.BytesIO()
    Image.new("RGBA", (300, 300), (255, 0, 0, 255)).save(output, "PNG")
    return output.getvalue()


def run_fashn(statuses, model="tryon-v1.6", submit_status=200):
    """Run one try-on. Return the image and the job that was submitted."""
    replies, submitted = iter(statuses), {}

    def server(request: httpx.Request) -> httpx.Response:
        assert request.headers["authorization"] == "Bearer secret"
        if request.method == "POST":
            submitted.update(json.loads(request.content))
            return httpx.Response(submit_status, json={"id": "job-1", "error": "OutOfCredits"})
        assert request.url.path == "/v1/status/job-1"
        return httpx.Response(200, json=next(replies))

    async def run() -> bytes:
        async with httpx.AsyncClient(transport=httpx.MockTransport(server)) as client:
            provider = FashnTryOnProvider("secret", model, client, poll_seconds=0)
            return await provider.generate(make_photo(), GARMENT, make_cutout())

    return asyncio.run(run()), submitted


COMPLETED = {
    "status": "completed",
    "output": ["data:image/jpeg;base64," + base64.b64encode(b"picture").decode()],
}


def test_fashn_waits_until_the_picture_is_ready():
    image, job = run_fashn([{"status": "in_queue"}, {"status": "processing"}, COMPLETED])
    assert image == b"picture"
    assert job["model_name"] == "tryon-v1.6"
    assert job["inputs"]["category"] == "tops"
    assert job["inputs"]["return_base64"] is True


def test_newer_fashn_model_gets_its_own_field_names():
    _, job = run_fashn([COMPLETED], model="tryon-max")
    assert "product_image" in job["inputs"]
    assert "garment_image" not in job["inputs"]


@pytest.mark.parametrize(
    ("name", "expected"), [("PoseError", PersonNotVisible), ("PipelineError", TryOnFailed)]
)
def test_fashn_failures_become_our_own_errors(name, expected):
    with pytest.raises(expected):
        run_fashn([{"status": "failed", "error": {"name": name, "message": "x"}}])


def test_out_of_credits():
    with pytest.raises(TryOnFailed):
        run_fashn([], submit_status=429)


def test_demo_changes_the_photo():
    photo = make_photo()
    result = asyncio.run(DemoTryOnProvider(0).generate(photo, GARMENT, make_cutout()))
    picture = Image.open(io.BytesIO(result))
    assert picture.size == (600, 900)
    red, green, _ = picture.getpixel((300, 300))
    assert red > 200 and green < 60


def test_fashn_without_a_key_fails_at_start_up():
    with pytest.raises(ValueError, match="FASHN_API_KEY"):
        create_try_on_provider(Settings(_env_file=None, try_on_provider="fashn", fashn_api_key=""))
