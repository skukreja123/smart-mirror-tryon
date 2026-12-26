"""Turns domain errors into HTTP responses. The only place that maps them."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.schemas import ErrorOut
from app.domain import errors

STATUS_CODES: dict[type[errors.AppError], int] = {
    errors.GarmentNotFound: 404,
    errors.SessionNotFound: 404,
    errors.InvalidPhoto: 422,
    errors.PersonNotVisible: 422,
    errors.TryOnLimitReached: 429,
    errors.TryOnFailed: 502,
    errors.AiBusy: 503,
}


async def _handle_app_error(_: Request, error: errors.AppError) -> JSONResponse:
    body = ErrorOut(code=error.code, message=error.message)
    return JSONResponse(body.model_dump(), status_code=STATUS_CODES.get(type(error), 500))


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(errors.AppError, _handle_app_error)
