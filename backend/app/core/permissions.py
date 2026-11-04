from enum import Enum

from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer

from app.core.database import get_db
from app.core.security import decode_token
from app.utils.mongo import oid


class Role(str, Enum):
    user = "user"
    creator = "creator"
    moderator = "moderator"
    finance = "finance"
    admin = "admin"
    super_admin = "super_admin"


oauth2 = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_current_user(token: str = Depends(oauth2), db=Depends(get_db)) -> dict:
    payload = decode_token(token, expected_type="access")
    user = await db.users.find_one({"_id": oid(payload["sub"])})
    if not user or user.get("status") != "active":
        raise HTTPException(401, "Account not available")
    return user


def require_roles(*roles: Role):
    """Server-side role check. Hiding a menu in the app is never enough."""
    allowed = {r.value for r in roles}

    async def checker(user: dict = Depends(get_current_user)) -> dict:
        if user.get("role") not in allowed:
            raise HTTPException(403, "Insufficient permissions")
        return user

    return checker
