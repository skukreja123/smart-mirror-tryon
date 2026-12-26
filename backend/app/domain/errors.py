"""Everything that can go wrong, in words a customer can understand.

`message` is shown on the kiosk screen. Technical detail belongs in the logs.
"""


class AppError(Exception):
    code = "unexpected"
    message = "Something went wrong. Please ask a member of staff."

    def __init__(self, message: str | None = None) -> None:
        self.message = message or self.message
        super().__init__(self.message)


class GarmentNotFound(AppError):
    code = "garment_not_found"
    message = "This item is no longer in the catalogue. Pick another one."


class SessionNotFound(AppError):
    code = "session_not_found"
    message = "Your session has ended. Press Start to begin again."


class InvalidPhoto(AppError):
    code = "invalid_photo"
    message = "The photo could not be read. Take it again."


class TryOnLimitReached(AppError):
    code = "try_on_limit_reached"
    message = "You have reached the limit for one visit. You can still see the items you tried."


class PersonNotVisible(AppError):
    code = "person_not_visible"
    message = "Your body is not clear in the photo. Go back and take a new one inside the outline."


class AiBusy(AppError):
    code = "ai_busy"
    message = "The AI is busy, or its free time for today is used up. Try again later."


class TryOnFailed(AppError):
    code = "try_on_failed"
    message = "This item could not be shown. Try again, or pick another one."
