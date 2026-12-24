import io

import pytest
from PIL import Image

from app.domain.errors import InvalidPhoto, SessionNotFound
from app.infrastructure.memory_session_store import MemorySessionStore
from app.services.photo_processing import MAX_SIZE, clean_photo
from tests.conftest import make_photo


def test_photo_is_turned_upright_shrunk_and_stripped():
    exif = Image.Exif()
    exif[0x0112] = 6  # Saved on its side by a phone.
    exif[0x010F] = "Camera maker"

    photo = Image.open(io.BytesIO(clean_photo(make_photo((3000, 2000), exif=exif))))

    assert photo.size == MAX_SIZE
    assert not photo.getexif()


def test_tiny_photo_is_refused():
    with pytest.raises(InvalidPhoto):
        clean_photo(make_photo((50, 50)))


def test_idle_photos_are_deleted_and_active_ones_are_kept():
    now = 0.0
    store = MemorySessionStore(idle_seconds=60, clock=lambda: now)
    forgotten, active = store.create(b"a"), store.create(b"b")

    now = 50
    store.get(active.id)
    now = 100

    assert store.delete_idle() == 1
    assert store.get(active.id).photo == b"b"
    with pytest.raises(SessionNotFound):
        store.get(forgotten.id)
