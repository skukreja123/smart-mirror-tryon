"""The open model is replaced by fakes: no download, internet or graphics card."""

import asyncio
import io
from types import SimpleNamespace

import pytest
from gradio_client.exceptions import AppError as SpaceError
from PIL import Image

from app.domain.errors import AiBusy, TryOnFailed
from app.infrastructure.try_on import huggingface_provider
from app.infrastructure.try_on.huggingface_provider import HuggingFaceTryOnProvider
from app.infrastructure.try_on.local_provider import LocalTryOnProvider
from tests.conftest import make_photo
from tests.test_providers import GARMENT, make_cutout


def try_on(provider) -> bytes:
    return asyncio.run(provider.generate(make_photo(), GARMENT, make_cutout()))


def test_local_model_is_called_the_way_its_licence_workaround_needs():
    used = {}

    def pipeline(**inputs):
        used.update(inputs)
        return SimpleNamespace(images=[Image.new("RGB", (576, 864), "blue")])

    result = Image.open(io.BytesIO(try_on(LocalTryOnProvider(pipeline, steps=20))))

    assert result.size == (576, 864)
    assert used["category"] == "tops"
    assert used["num_timesteps"] == 20
    assert used["garment_photo_type"] == "flat-lay"
    assert used["segmentation_free"] is True


def test_local_model_crash_becomes_our_own_error():
    def pipeline(**_):
        raise RuntimeError("CUDA out of memory")

    with pytest.raises(TryOnFailed):
        try_on(LocalTryOnProvider(pipeline, steps=20))


@pytest.mark.parametrize(
    ("message", "expected"),
    [("You have exceeded your GPU quota", AiBusy), ("Something broke", TryOnFailed)],
)
def test_hugging_face_problems_become_our_own_errors(monkeypatch, message, expected):
    class RefusingSpace:
        def __init__(self, *_, **__): ...

        def submit(self, **_):
            raise SpaceError(message)

    monkeypatch.setattr(huggingface_provider, "Client", RefusingSpace)
    with pytest.raises(expected):
        try_on(HuggingFaceTryOnProvider("some/space"))
