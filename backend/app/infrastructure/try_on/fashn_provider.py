"""Real try-on images from the FASHN API (https://docs.fashn.ai).

FASHN works in two steps: we submit a job, then ask for its status until done.
"""

import asyncio
import base64
import io
import logging
from typing import Any

import httpx
from PIL import Image

from app.domain.errors import AppError, PersonNotVisible, TryOnFailed
from app.domain.models import Category, Garment

logger = logging.getLogger(__name__)

API_URL = "https://api.fashn.ai/v1"
IN_PROGRESS = {"starting", "in_queue", "processing"}
CATEGORY_NAMES = {
    Category.TOP: "tops",
    Category.BOTTOM: "bottoms",
    Category.ONE_PIECE: "one-pieces",
}


class FashnTryOnProvider:
    name = "fashn"

    def __init__(
        self,
        api_key: str,
        model: str,
        client: httpx.AsyncClient | None = None,
        poll_seconds: float = 1.0,
        timeout_seconds: float = 90.0,
    ) -> None:
        self._model = model
        self._poll_seconds = poll_seconds
        self._timeout_seconds = timeout_seconds
        self._headers = {"Authorization": f"Bearer {api_key}"}
        self._client = client or httpx.AsyncClient(timeout=30)

    async def generate(self, photo: bytes, garment: Garment, garment_image: bytes) -> bytes:
        cloth = await asyncio.to_thread(_on_white, garment_image)
        try:
            async with asyncio.timeout(self._timeout_seconds):
                job_id = await self._submit(self._build_inputs(photo, garment, cloth))
                return await self._wait_for_result(job_id)
        except (httpx.HTTPError, TimeoutError, ValueError, KeyError, IndexError) as error:
            # The type only: some of these errors could contain image data.
            logger.error("FASHN call failed: %s", type(error).__name__)
            raise TryOnFailed() from error

    async def close(self) -> None:
        await self._client.aclose()

    def _build_inputs(self, photo: bytes, garment: Garment, cloth: bytes) -> dict[str, Any]:
        shared = {
            "model_image": _to_data_uri(photo),
            "output_format": "jpeg",
            # Keeps the result off FASHN's public CDN.
            "return_base64": True,
        }
        if self._model == "tryon-max":
            return shared | {"product_image": _to_data_uri(cloth), "generation_mode": "fast"}
        return shared | {
            "garment_image": _to_data_uri(cloth),
            "category": CATEGORY_NAMES[garment.category],
            "mode": "balanced",
        }

    async def _submit(self, inputs: dict[str, Any]) -> str:
        # Never retried automatically: a retry could be charged twice.
        response = await self._client.post(
            f"{API_URL}/run",
            headers=self._headers,
            json={"model_name": self._model, "inputs": inputs},
        )
        if response.is_error:
            logger.error("FASHN refused the job: HTTP %s %s",
                         response.status_code, _error_name(response))
            raise TryOnFailed()
        return response.json()["id"]

    async def _wait_for_result(self, job_id: str) -> bytes:
        while True:
            response = await self._client.get(f"{API_URL}/status/{job_id}", headers=self._headers)
            response.raise_for_status()
            job = response.json()

            if job["status"] == "completed":
                return base64.b64decode(job["output"][0].partition(",")[2], validate=True)
            if job["status"] not in IN_PROGRESS:
                raise _to_app_error(job.get("error") or {})
            await asyncio.sleep(self._poll_seconds)


def _to_app_error(error: dict[str, Any]) -> AppError:
    name = error.get("name", "unknown")
    logger.error("FASHN job failed: %s", name)
    return PersonNotVisible() if name == "PoseError" else TryOnFailed()


def _error_name(response: httpx.Response) -> str:
    try:
        return str(response.json().get("error"))
    except (ValueError, AttributeError):
        return "unknown"


def _on_white(image: bytes) -> bytes:
    """Put a cut-out garment on white, because JPEG has no transparency."""
    cutout = Image.open(io.BytesIO(image)).convert("RGBA")
    flat = Image.new("RGB", cutout.size, "white")
    flat.paste(cutout, mask=cutout)
    output = io.BytesIO()
    flat.save(output, "JPEG", quality=92)
    return output.getvalue()


def _to_data_uri(jpeg: bytes) -> str:
    return "data:image/jpeg;base64," + base64.b64encode(jpeg).decode()
