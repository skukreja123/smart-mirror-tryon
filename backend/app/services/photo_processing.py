"""Turns whatever the browser sent into one small, clean JPEG."""

import io

from PIL import Image, ImageCms, ImageOps, UnidentifiedImageError

from app.domain.errors import InvalidPhoto

MAX_SIZE = (864, 1296)  # The size the try-on model works at. Larger is wasted.
MIN_SIDE = 200
MAX_PIXELS = 40_000_000


def clean_photo(raw: bytes) -> bytes:
    """Fix the rotation and colours, shrink, and drop metadata such as GPS."""
    try:
        with Image.open(io.BytesIO(raw)) as original:
            if original.width * original.height > MAX_PIXELS:
                raise InvalidPhoto()
            photo = _to_srgb(ImageOps.exif_transpose(original))
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError,
            Image.DecompressionBombError) as error:
        raise InvalidPhoto() from error

    if min(photo.size) < MIN_SIDE:
        raise InvalidPhoto()

    photo.thumbnail(MAX_SIZE, Image.Resampling.LANCZOS)
    # A fresh image, so no metadata from the original can be carried over.
    clean = Image.new("RGB", photo.size)
    clean.paste(photo)
    output = io.BytesIO()
    clean.save(output, "JPEG", quality=92)
    return output.getvalue()


def _to_srgb(image: Image.Image) -> Image.Image:
    profile = image.info.get("icc_profile")
    if profile and image.mode == "RGB":
        try:
            source = ImageCms.ImageCmsProfile(io.BytesIO(profile))
            return ImageCms.profileToProfile(image, source, ImageCms.createProfile("sRGB"))
        except (ImageCms.PyCMSError, OSError):
            pass  # A broken profile is no reason to reject the photo.
    return image.convert("RGB")
