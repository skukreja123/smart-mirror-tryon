"""HTTP endpoints. They translate requests and hold no business rules."""

from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, UploadFile, status
from fastapi.responses import FileResponse

from app.api.schemas import GarmentOut, HealthOut, SessionOut, TryOnIn
from app.domain.errors import InvalidPhoto
from app.services.fitting_service import FittingService

MAX_PHOTO_BYTES = 8 * 1024 * 1024

router = APIRouter(prefix="/api")


def get_fitting_service(request: Request) -> FittingService:
    return request.app.state.fitting_service


Fitting = Annotated[FittingService, Depends(get_fitting_service)]


@router.get("/health")
def health(request: Request) -> HealthOut:
    return HealthOut(
        status="ok",
        provider=request.app.state.provider_name,
        sample_person=request.app.state.sample_person_file is not None,
    )


@router.get("/sample-person", response_class=FileResponse)
def sample_person(request: Request) -> Response:
    """A stand-in for the customer, for testing without a camera."""
    file = request.app.state.sample_person_file
    return FileResponse(file) if file else Response(status_code=status.HTTP_404_NOT_FOUND)


@router.get("/garments")
def list_garments(fitting: Fitting) -> list[GarmentOut]:
    return [GarmentOut.from_garment(garment) for garment in fitting.list_garments()]


@router.post("/sessions", status_code=status.HTTP_201_CREATED)
async def start_session(photo: UploadFile, fitting: Fitting) -> SessionOut:
    raw_photo = await photo.read(MAX_PHOTO_BYTES + 1)
    if len(raw_photo) > MAX_PHOTO_BYTES:
        raise InvalidPhoto()
    session = await fitting.start_session(raw_photo)
    return SessionOut(id=session.id)


@router.post("/sessions/{session_id}/try-ons", response_class=Response)
async def try_on(session_id: str, body: TryOnIn, fitting: Fitting) -> Response:
    image = await fitting.try_on(session_id, body.garment_id)
    return Response(image, media_type="image/jpeg", headers={"Cache-Control": "no-store"})


@router.delete("/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
def end_session(session_id: str, fitting: Fitting) -> None:
    fitting.end_session(session_id)
