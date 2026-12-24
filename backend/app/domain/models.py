"""The things this product is about: garments and customer sessions.

Nothing here knows about HTTP, files or any AI company.
"""

import asyncio
from dataclasses import dataclass, field
from enum import StrEnum


class Category(StrEnum):
    TOP = "top"
    BOTTOM = "bottom"
    ONE_PIECE = "one_piece"


@dataclass(frozen=True)
class Garment:
    id: str
    name: str
    category: Category
    colour: str
    price_pkr: int
    image_file: str


@dataclass
class Session:
    """One customer's visit. It lives in memory only and holds their photo."""

    id: str
    photo: bytes
    last_active_at: float
    results: dict[str, bytes] = field(default_factory=dict)
    """Finished try-on images, by garment id."""
    attempts: int = 0
    """How many times the AI was asked for an image."""
    lock: asyncio.Lock = field(default_factory=asyncio.Lock, repr=False)
    """Held during a try-on, so a double press never pays twice."""
