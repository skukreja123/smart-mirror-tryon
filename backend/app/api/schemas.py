"""The shape of the JSON the browser sends and receives."""

from pydantic import BaseModel

from app.domain.models import Category, Garment


class HealthOut(BaseModel):
    status: str
    provider: str
    sample_person: bool


class GarmentOut(BaseModel):
    id: str
    name: str
    category: Category
    colour: str
    price_pkr: int
    image_url: str

    @classmethod
    def from_garment(cls, garment: Garment) -> "GarmentOut":
        return cls(
            id=garment.id,
            name=garment.name,
            category=garment.category,
            colour=garment.colour,
            price_pkr=garment.price_pkr,
            image_url=f"/api/garment-images/{garment.image_file}",
        )


class SessionOut(BaseModel):
    id: str


class TryOnIn(BaseModel):
    garment_id: str


class ErrorOut(BaseModel):
    code: str
    message: str
