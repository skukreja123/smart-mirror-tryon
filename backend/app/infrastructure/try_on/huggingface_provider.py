"""The open FASHN model, run for free on Hugging Face's computers.

Good for testing without a graphics card. Hugging Face gives each account only
a few free minutes a day, so this is not for a real shop.
"""

import asyncio
import io
import logging
import tempfile
import threading
from pathlib import Path

import httpx
from gradio_client import Client, handle_file
from gradio_client.exceptions import AppError as SpaceError
from PIL import Image

from app.domain.errors import AiBusy, TryOnFailed
from app.domain.models import Garment
from app.infrastructure.try_on.fashn_names import CATEGORY_NAMES
from app.infrastructure.try_on.images import encode_jpeg, flatten_on_white

logger = logging.getLogger(__name__)

STEPS = 30  # FASHN's "balanced" setting. More is slower and uses more free time.
TIMEOUT_SECONDS = 180
BUSY_WORDS = ("quota", "no gpu", "queue is full")


class HuggingFaceTryOnProvider:
    name = "huggingface"

    def __init__(self, space: str, token: str | None = None) -> None:
        self._space = space
        self._token = token or None
        self._client: Client | None = None
        self._connecting = threading.Lock()

    async def generate(self, photo: bytes, garment: Garment, garment_image: bytes) -> bytes:
        return await asyncio.to_thread(self._generate, photo, garment, garment_image)

    def _generate(self, photo: bytes, garment: Garment, garment_image: bytes) -> bytes:
        try:
            return self._ask_space(photo, garment, garment_image)
        except SpaceError as error:
            logger.error("Hugging Face refused the try-on: %s", str(error)[:300])
            busy = any(word in str(error).lower() for word in BUSY_WORDS)
            raise (AiBusy() if busy else TryOnFailed()) from error
        except Exception as error:  # The client library raises many kinds of error.
            logger.error("Hugging Face call failed: %s: %s", type(error).__name__, str(error)[:300])
            raise TryOnFailed() from error

    def _ask_space(self, photo: bytes, garment: Garment, garment_image: bytes) -> bytes:
        client = self._connect()
        # The library only uploads files, so the photo is on disk while it uploads
        # and is deleted as soon as the answer arrives.
        with tempfile.TemporaryDirectory() as folder:
            person_file, garment_file = Path(folder, "person.jpg"), Path(folder, "garment.jpg")
            person_file.write_bytes(photo)
            garment_file.write_bytes(encode_jpeg(flatten_on_white(garment_image)))
            job = client.submit(
                person_image=handle_file(person_file),
                garment_image=handle_file(garment_file),
                category=CATEGORY_NAMES[garment.category],
                garment_photo_type="flat-lay",
                num_timesteps=STEPS,
                guidance_scale=1.5,
                seed=42,
                segmentation_free=True,
                api_name="/try_on",
            )
            result = job.result(timeout=TIMEOUT_SECONDS)
        return self._download(result["url"])

    def _download(self, url: str) -> bytes:
        headers = {"Authorization": f"Bearer {self._token}"} if self._token else {}
        response = httpx.get(url, headers=headers, timeout=60)
        response.raise_for_status()
        return encode_jpeg(Image.open(io.BytesIO(response.content)))

    def _connect(self) -> Client:
        """Connect on first use, so the kiosk can start without internet."""
        with self._connecting:
            if self._client is None:
                self._client = Client(
                    self._space, token=self._token, download_files=False,
                    verbose=False, analytics_enabled=False,
                )
            return self._client
