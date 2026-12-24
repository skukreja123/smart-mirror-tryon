"""Reads the catalogue from `data/garments.json`. Enough for one shop."""

from pathlib import Path

from pydantic import TypeAdapter

from app.domain.errors import GarmentNotFound
from app.domain.models import Garment


class JsonGarmentRepository:
    def __init__(self, catalogue_file: Path, images_dir: Path) -> None:
        self._images_dir = images_dir
        garments = TypeAdapter(list[Garment]).validate_json(catalogue_file.read_bytes())
        self._garments = {garment.id: garment for garment in garments}
        self._check(garments)

    def list_all(self) -> list[Garment]:
        return list(self._garments.values())

    def get(self, garment_id: str) -> Garment:
        try:
            return self._garments[garment_id]
        except KeyError:
            raise GarmentNotFound() from None

    def read_image(self, garment: Garment) -> bytes:
        return (self._images_dir / garment.image_file).read_bytes()

    def _check(self, garments: list[Garment]) -> None:
        """Find catalogue mistakes at start-up, not in front of a customer."""
        if len(self._garments) != len(garments):
            raise ValueError("garments.json has two items with the same id")
        missing = [g.image_file for g in garments if not (self._images_dir / g.image_file).is_file()]
        if missing:
            raise ValueError(f"garments.json names images that do not exist: {missing}")
