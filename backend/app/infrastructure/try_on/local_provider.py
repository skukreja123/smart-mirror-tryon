"""The open FASHN model, run on this computer's own graphics card.

Free for every picture, and customer photos never leave the machine.
Set-up steps are in docs/AI_SETUP.md.
"""

import asyncio
import io
import logging
from pathlib import Path
from typing import Any

from PIL import Image

from app.domain.errors import TryOnFailed
from app.domain.models import Garment
from app.infrastructure.try_on.fashn_names import CATEGORY_NAMES
from app.infrastructure.try_on.images import encode_jpeg, flatten_on_white

logger = logging.getLogger(__name__)


class LocalTryOnProvider:
    name = "local"

    def __init__(self, pipeline: Any, steps: int) -> None:
        self._pipeline = pipeline
        self._steps = steps
        self._gpu = asyncio.Lock()  # The card has memory for one picture at a time.

    async def generate(self, photo: bytes, garment: Garment, garment_image: bytes) -> bytes:
        async with self._gpu:
            return await asyncio.to_thread(self._generate, photo, garment, garment_image)

    def _generate(self, photo: bytes, garment: Garment, garment_image: bytes) -> bytes:
        try:
            output = self._pipeline(
                person_image=Image.open(io.BytesIO(photo)).convert("RGB"),
                garment_image=flatten_on_white(garment_image),
                category=CATEGORY_NAMES[garment.category],
                # These two settings are what makes SkippedHumanParser safe.
                garment_photo_type="flat-lay",
                segmentation_free=True,
                num_timesteps=self._steps,
            )
        except Exception as error:  # Out of memory, driver problems, and so on.
            logger.exception("The local AI model failed")
            raise TryOnFailed() from error
        return encode_jpeg(output.images[0])


class SkippedHumanParser:
    """Stands in for FASHN's human parser, whose licence forbids commercial use.

    The pipeline always calls the parser, but ignores its answer when the garment
    is photographed alone ("flat-lay") and segmentation_free is on.
    """

    def predict(self, image: Any) -> Any:
        import numpy as np  # Installed together with the local AI.

        return np.zeros(image.shape[:2], dtype=np.uint8)


def load_pipeline(weights_dir: Path) -> Any:
    """Load the model onto the graphics card. Takes a while, so do it at start-up."""
    try:
        import torch
        from fashn_vton import TryOnPipeline
    except ImportError as error:
        raise RuntimeError("The local AI is not installed. Follow docs/AI_SETUP.md.") from error

    if not torch.cuda.is_available():
        raise RuntimeError(
            "No usable NVIDIA graphics card was found. Follow docs/AI_SETUP.md, "
            "or set TRY_ON_PROVIDER=huggingface."
        )

    class CommercialSafePipeline(TryOnPipeline):
        def _setup_hp_model(self) -> None:
            self.hp_model = SkippedHumanParser()

    return CommercialSafePipeline(weights_dir=str(weights_dir))
