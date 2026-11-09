from pathlib import PurePosixPath
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from starlette.concurrency import run_in_threadpool

from app.core.database import get_db
from app.core.permissions import get_current_user
from app.repositories.media_repository import create_media
from app.schemas.media import MediaUploadResponse
from app.services.r2_storage import (
    R2StorageError,
    upload_bytes,
    delete_object,
)
from app.services.video_upload_service import (
    MAX_IMAGE_BYTES,
    MAX_VIDEO_BYTES,
    validate_media,
)

router = APIRouter(prefix="/media", tags=["media"])


@router.get("/health")
async def media_health():
    return {"feature": "media", "status": "scaffold"}


@router.post(
    "/upload",
    response_model=MediaUploadResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_media(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
    db=Depends(get_db),
):
    """Upload an authenticated user's image or video to private R2 storage."""

    content_type = (file.content_type or "").lower().strip()

    if content_type not in {
        "image/jpeg",
        "image/png",
        "image/webp",
        "video/mp4",
        "video/webm",
    }:
        raise HTTPException(415, "Unsupported media format.")

    max_bytes = MAX_IMAGE_BYTES if content_type.startswith("image/") else MAX_VIDEO_BYTES
    content = await file.read(max_bytes + 1)

    if len(content) > max_bytes:
        limit_mb = max_bytes // (1024 * 1024)
        raise HTTPException(413, f"File exceeds the {limit_mb} MB upload limit.")

    try:
        validated = validate_media(content, content_type)
    except ValueError as exc:
        raise HTTPException(415, str(exc)) from exc

    owner_id = current_user.get("_id")

    if owner_id is None:
        raise HTTPException(401, "Authenticated user ID is missing.")

    filename = PurePosixPath(
        (file.filename or "upload").replace("\\", "/")
    ).name[:255]

    object_key = (
        f"users/{owner_id}/"
        f"{validated.media_type}/{uuid4().hex}{validated.extension}"
    )

    try:
        await run_in_threadpool(
            upload_bytes,
            object_key,
            content,
            validated.content_type,
        )
    except R2StorageError as exc:
        raise HTTPException(
            503,
            "Media storage is temporarily unavailable.",
        ) from exc

    try:
        record = await create_media(
            db,
            owner_id=owner_id,
            object_key=object_key,
            original_filename=filename,
            content_type=validated.content_type,
            media_type=validated.media_type,
            size_bytes=validated.size_bytes,
        )
    except Exception as exc:
        try:
            await run_in_threadpool(delete_object, object_key)
        except R2StorageError:
            pass
        raise HTTPException(
            500,
            "Media metadata could not be saved.",
        ) from exc

    return MediaUploadResponse(
        id=str(record["_id"]),
        media_type=record["media_type"],
        content_type=record["content_type"],
        size_bytes=record["size_bytes"],
        status=record["status"],
    )