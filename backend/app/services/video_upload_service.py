from dataclasses import dataclass


MAX_IMAGE_BYTES = 10 * 1024 * 1024
MAX_VIDEO_BYTES = 100 * 1024 * 1024


@dataclass(frozen=True)
class ValidatedMedia:
    media_type: str
    content_type: str
    extension: str
    size_bytes: int


IMAGE_SIGNATURES = {
    "image/jpeg": lambda data: data.startswith(b"\xff\xd8\xff"),
    "image/png": lambda data: data.startswith(b"\x89PNG\r\n\x1a\n"),
    "image/webp": lambda data: (
        len(data) >= 12
        and data[:4] == b"RIFF"
        and data[8:12] == b"WEBP"
    ),
}

VIDEO_SIGNATURES = {
    "video/mp4": lambda data: (
        len(data) >= 12 and data[4:8] == b"ftyp"
    ),
    "video/webm": lambda data: (
        data.startswith(b"\x1a\x45\xdf\xa3")
    ),
}

EXTENSIONS = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "video/mp4": ".mp4",
    "video/webm": ".webm",
}


def validate_media(
    content: bytes,
    declared_content_type: str,
) -> ValidatedMedia:
    """Validate media size, declared type and file signature."""

    if not isinstance(content, bytes) or not content:
        raise ValueError("The uploaded file is empty or invalid.")

    if declared_content_type not in EXTENSIONS:
        raise ValueError("This media format is not supported.")

    is_image = declared_content_type in IMAGE_SIGNATURES
    max_size = MAX_IMAGE_BYTES if is_image else MAX_VIDEO_BYTES

    if len(content) > max_size:
        limit_mb = max_size // (1024 * 1024)
        raise ValueError(f"File exceeds the {limit_mb} MB size limit.")

    signatures = IMAGE_SIGNATURES if is_image else VIDEO_SIGNATURES

    if not signatures[declared_content_type](content):
        raise ValueError("File content does not match its declared media type.")

    return ValidatedMedia(
        media_type="image" if is_image else "video",
        content_type=declared_content_type,
        extension=EXTENSIONS[declared_content_type],
        size_bytes=len(content),
    )