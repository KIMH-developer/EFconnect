from functools import lru_cache

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError

from app.core.config import get_settings


class R2StorageError(Exception):
    """Raised when Cloudflare R2 storage operations fail."""


@lru_cache(maxsize=1)
def get_r2_client():
    settings = get_settings()

    required = (
        settings.r2_access_key_id,
        settings.r2_secret_access_key,
        settings.r2_endpoint_url,
        settings.r2_bucket_name,
    )

    if not all(required):
        raise R2StorageError("Cloudflare R2 configuration is incomplete.")

    return boto3.client(
        "s3",
        endpoint_url=settings.r2_endpoint_url,
        aws_access_key_id=settings.r2_access_key_id,
        aws_secret_access_key=settings.r2_secret_access_key,
        region_name=settings.r2_region or "auto",
        config=Config(
            signature_version="s3v4",
            retries={"max_attempts": 3, "mode": "standard"},
            connect_timeout=5,
            read_timeout=60,
        ),
    )


def upload_bytes(object_key: str, content: bytes, content_type: str) -> str:
    if not object_key or not content:
        raise ValueError("Object key and file content are required.")

    settings = get_settings()

    try:
        get_r2_client().put_object(
            Bucket=settings.r2_bucket_name,
            Key=object_key,
            Body=content,
            ContentType=content_type,
            CacheControl="private, no-store",
        )
        return object_key
    except (BotoCoreError, ClientError) as exc:
        raise R2StorageError("The media file could not be stored.") from exc


def create_download_url(object_key: str, expires_in: int = 300) -> str:
    if not object_key:
        raise ValueError("Object key is required.")

    if not 1 <= expires_in <= 3600:
        raise ValueError("Download link expiry must be between 1 and 3600 seconds.")

    settings = get_settings()

    try:
        return get_r2_client().generate_presigned_url(
            "get_object",
            Params={"Bucket": settings.r2_bucket_name, "Key": object_key},
            ExpiresIn=expires_in,
        )
    except (BotoCoreError, ClientError) as exc:
        raise R2StorageError("A temporary media link could not be created.") from exc


def delete_object(object_key: str) -> None:
    if not object_key:
        raise ValueError("Object key is required.")

    settings = get_settings()

    try:
        get_r2_client().delete_object(
            Bucket=settings.r2_bucket_name,
            Key=object_key,
        )
    except (BotoCoreError, ClientError) as exc:
        raise R2StorageError("The media file could not be deleted.") from exc