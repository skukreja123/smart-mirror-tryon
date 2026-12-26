"""Picture helpers shared by the providers."""

import io

from PIL import Image


def flatten_on_white(image: bytes) -> Image.Image:
    """Put a cut-out garment on white, because the AI models expect no transparency."""
    cutout = Image.open(io.BytesIO(image)).convert("RGBA")
    flat = Image.new("RGB", cutout.size, "white")
    flat.paste(cutout, mask=cutout)
    return flat


def encode_jpeg(image: Image.Image) -> bytes:
    output = io.BytesIO()
    image.convert("RGB").save(output, "JPEG", quality=92)
    return output.getvalue()
