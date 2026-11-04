from datetime import datetime, timedelta, timezone
from typing import Literal

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field

from app.core.database import get_db
from app.core.permissions import get_current_user
from app.utils.mongo import ser

router = APIRouter(prefix="/stories", tags=["stories"])


class StoryIn(BaseModel):
    media_type: Literal["image", "video", "text"] = "text"
    media_url: str | None = Field(None, max_length=2048)
    text: str = Field("", max_length=500)
    background: str = Field("#101828", max_length=24)


@router.post("", status_code=201)
async def create_story(
    body: StoryIn,
    user=Depends(get_current_user),
    db=Depends(get_db),
):
    now = datetime.now(timezone.utc)
    doc = {
        "author_id": user["_id"],
        **body.model_dump(),
        "created_at": now,
        "expires_at": now + timedelta(hours=24),
        "view_count": 0,
    }
    result = await db.stories.insert_one(doc)
    doc["_id"] = result.inserted_id
    return ser(doc)


@router.get("")
async def list_stories(
    limit: int = Query(50, ge=1, le=100),
    user=Depends(get_current_user),
    db=Depends(get_db),
):
    now = datetime.now(timezone.utc)

    followed = [
        item["followee_id"]
        async for item in db.follows.find(
            {"follower_id": user["_id"]},
            {"followee_id": 1},
        )
    ]

    author_ids = [user["_id"]] + followed

    docs = await db.stories.find(
        {
            "author_id": {"$in": author_ids},
            "expires_at": {"$gt": now},
        }
    ).sort("created_at", -1).limit(limit).to_list(limit)

    authors = await db.users.find(
        {
            "_id": {"$in": author_ids},
            "status": "active",
        },
        {
            "username": 1,
            "display_name": 1,
        },
    ).to_list(len(author_ids))

    author_map = {
        str(author["_id"]): {
            "username": author.get("username", ""),
            "display_name": author.get("display_name", ""),
        }
        for author in authors
    }

    items = []
    for doc in docs:
        item = ser(doc)
        author_id = str(doc["author_id"])
        item["author"] = {
            "id": author_id,
            **author_map.get(author_id, {}),
        }
        item["is_own"] = doc["author_id"] == user["_id"]
        items.append(item)

    items.sort(key=lambda item: not item["is_own"])

    return {"items": items}

