from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from app.core.database import get_db
from app.core.permissions import get_current_user
from app.utils.mongo import oid, ser

router = APIRouter(prefix="/messaging", tags=["messaging"])

class MessageIn(BaseModel):
    recipient_id: str = Field(min_length=24, max_length=24)
    text: str = Field(min_length=1, max_length=4000)

@router.post("/messages", status_code=201)
async def send_message(body: MessageIn, user=Depends(get_current_user), db=Depends(get_db)):
    recipient = oid(body.recipient_id)
    if recipient == user["_id"]:
        raise HTTPException(422, "You cannot message yourself")
    if not await db.users.find_one({"_id": recipient, "status": "active"}, {"_id": 1}):
        raise HTTPException(404, "Recipient not found")
    now = datetime.now(timezone.utc)
    doc = {"sender_id": user["_id"], "recipient_id": recipient, "text": body.text,
           "created_at": now, "read_at": None, "deleted_for": []}
    result = await db.messages.insert_one(doc); doc["_id"] = result.inserted_id
    return ser(doc)

@router.get("/conversations")
async def conversations(user=Depends(get_current_user), db=Depends(get_db)):
    # Most recent messages are grouped by the other participant; bounded query protects the database.
    docs = await db.messages.find({"$or": [{"sender_id": user["_id"]}, {"recipient_id": user["_id"]}]}).sort("created_at", -1).limit(500).to_list(500)
    latest = {}
    for msg in docs:
        other = msg["recipient_id"] if msg["sender_id"] == user["_id"] else msg["sender_id"]
        key = str(other)
        if key not in latest:
            profile = await db.users.find_one({"_id": other}, {"username": 1, "display_name": 1, "avatar_url": 1})
            latest[key] = {"user": ser(profile) if profile else {"_id": key}, "last_message": ser(msg)}
    return {"items": list(latest.values())}

@router.get("/messages/{other_user_id}")
async def list_messages(other_user_id: str, limit: int = Query(50, ge=1, le=100), user=Depends(get_current_user), db=Depends(get_db)):
    other = oid(other_user_id)
    query = {"$or": [{"sender_id": user["_id"], "recipient_id": other}, {"sender_id": other, "recipient_id": user["_id"]}]}
    docs = await db.messages.find(query).sort("created_at", -1).limit(limit).to_list(limit)
    await db.messages.update_many({"sender_id": other, "recipient_id": user["_id"], "read_at": None}, {"$set": {"read_at": datetime.now(timezone.utc)}})
    return {"items": [ser(d) for d in reversed(docs)]}
