"""A free stand-in for the AI, for building and testing the kiosk.

It pastes the garment picture where the on-screen outline puts the body, and
stamps the result so nobody mistakes it for a real try-on.
"""

import asyncio
import io

from PIL import Image, ImageDraw, ImageFont

from app.domain.models import Category, Garment

# Where each category goes, as fractions of the photo: centre x, top y, width.
PLACEMENT = {
    Category.TOP: (0.5, 0.205, 0.50),
    Category.BOTTOM: (0.5, 0.50, 0.27),
    Category.ONE_PIECE: (0.5, 0.205, 0.50),
}


class DemoTryOnProvider:
    name = "demo"

    def __init__(self, delay_seconds: float = 2.0) -> None:
        self._delay_seconds = delay_seconds  # Imitates the wait for a real AI.

    async def generate(self, photo: bytes, garment: Garment, garment_image: bytes) -> bytes:
        await asyncio.sleep(self._delay_seconds)
        return await asyncio.to_thread(self._compose, photo, garment, garment_image)

    @staticmethod
    def _compose(photo: bytes, garment: Garment, garment_image: bytes) -> bytes:
        person = Image.open(io.BytesIO(photo)).convert("RGB")
        cloth = Image.open(io.BytesIO(garment_image)).convert("RGBA")
        cloth = cloth.crop(cloth.getchannel("A").getbbox())

        centre_x, top_y, width_share = PLACEMENT[garment.category]
        width = round(person.width * width_share)
        cloth = cloth.resize((width, round(cloth.height * width / cloth.width)))
        position = (round(person.width * centre_x - width / 2), round(person.height * top_y))
        person.paste(cloth, position, cloth)

        _stamp(person)
        output = io.BytesIO()
        person.save(output, "JPEG", quality=90)
        return output.getvalue()


def _stamp(image: Image.Image) -> None:
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default(size=max(14, image.width // 28))
    height = font.size * 2
    draw.rectangle((0, image.height - height, image.width, image.height), fill=(42, 24, 48))
    draw.text(
        (image.width / 2, image.height - height / 2),
        "Demo picture, not a real AI try-on",
        font=font, fill="white", anchor="mm",
    )
