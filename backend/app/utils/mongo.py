from bson import ObjectId
from fastapi import HTTPException


def oid(value: str) -> ObjectId:
    if not ObjectId.is_valid(value):
        raise HTTPException(422, "Invalid id")
    return ObjectId(value)


def ser(doc: dict | None) -> dict | None:
    if doc is None:
        return None
    out = {}
    for key, value in doc.items():
        if key == "_id":
            out["id"] = str(value)
        elif isinstance(value, ObjectId):
            out[key] = str(value)
        else:
            out[key] = value
    return out
