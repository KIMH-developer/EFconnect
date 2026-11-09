from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


MediaType = Literal["image", "video"]


class MediaUploadResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    media_type: MediaType
    content_type: str
    size_bytes: int = Field(gt=0)
    status: Literal["ready"]


class MediaMetadataResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    media_type: MediaType
    content_type: str
    original_filename: str
    size_bytes: int = Field(gt=0)
    status: Literal["ready"]
    created_at: datetime


class MediaDownloadResponse(BaseModel):
    media_id: str
    download_url: str
    expires_in: int = Field(gt=0, le=3600)