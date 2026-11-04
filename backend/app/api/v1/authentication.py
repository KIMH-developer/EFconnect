import hashlib
import hmac
import secrets
from datetime import date, datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from pymongo.errors import DuplicateKeyError

from app.core.config import get_settings
from app.core.database import get_db
from app.core.email_service import send_code_email
from app.core.permissions import get_current_user
from app.core.security import create_token, decode_token, hash_password, verify_password
from app.schemas.auth import (
    EmailCodeIn,
    EmailIn,
    RefreshIn,
    RegisterIn,
    ResetPasswordIn,
    TokenOut,
)
from app.utils.mongo import ser

router = APIRouter(prefix="/auth", tags=["auth"])


def _age(dob: date) -> int:
    today = date.today()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))


def _tokens(user_id: str) -> TokenOut:
    settings = get_settings()
    return TokenOut(
        access_token=create_token(
            user_id, "access",
            timedelta(minutes=settings.access_token_minutes),
        ),
        refresh_token=create_token(
            user_id, "refresh",
            timedelta(days=settings.refresh_token_days),
        ),
    )


def _code_hash(salt: str, code: str) -> str:
    return hashlib.sha256((salt + code).encode()).hexdigest()


async def _issue_code(db, email: str, purpose: str) -> None:
    settings = get_settings()
    now = datetime.now(timezone.utc)

    previous = await db.email_codes.find_one(
        {"email": email, "purpose": purpose}
    )
    if previous:
        created = previous["created_at"]
        if created.tzinfo is None:
            created = created.replace(tzinfo=timezone.utc)
        elapsed = (now - created).total_seconds()
        if elapsed < settings.email_code_resend_seconds:
            raise HTTPException(
                429,
                f"Please wait {settings.email_code_resend_seconds - int(elapsed)} seconds before requesting another code.",
            )

    code = f"{secrets.randbelow(1_000_000):06d}"
    salt = secrets.token_hex(16)

    await db.email_codes.replace_one(
        {"email": email, "purpose": purpose},
        {
            "email": email,
            "purpose": purpose,
            "salt": salt,
            "code_hash": _code_hash(salt, code),
            "attempts": 0,
            "created_at": now,
            "expires_at": now + timedelta(
                minutes=settings.email_code_expiry_minutes
            ),
        },
        upsert=True,
    )

    try:
        await send_code_email(email, code, purpose)
    except Exception:
        await db.email_codes.delete_one(
            {"email": email, "purpose": purpose}
        )
        raise HTTPException(
            503,
            "We could not send your email code. Please try again later.",
        )


async def _check_code(db, email: str, purpose: str, code: str) -> bool:
    settings = get_settings()
    record = await db.email_codes.find_one(
        {"email": email, "purpose": purpose}
    )

    if not record:
        return False

    now = datetime.now(timezone.utc)
    expires = record["expires_at"]
    if expires.tzinfo is None:
        expires = expires.replace(tzinfo=timezone.utc)

    if expires <= now or record["attempts"] >= settings.email_code_max_attempts:
        await db.email_codes.delete_one({"_id": record["_id"]})
        return False

    expected = _code_hash(record["salt"], code)
    if not hmac.compare_digest(expected, record["code_hash"]):
        await db.email_codes.update_one(
            {"_id": record["_id"]},
            {"$inc": {"attempts": 1}},
        )
        if record["attempts"] + 1 >= settings.email_code_max_attempts:
            await db.email_codes.delete_one({"_id": record["_id"]})
        return False

    await db.email_codes.delete_one({"_id": record["_id"]})
    return True


@router.post("/register", status_code=201)
async def register(body: RegisterIn, db=Depends(get_db)):
    if _age(body.date_of_birth) < get_settings().min_signup_age:
        raise HTTPException(403, "Age requirement not met")

    email = body.email.lower()
    doc = {
        "email": email,
        "username": body.username,
        "password_hash": hash_password(body.password),
        "date_of_birth": body.date_of_birth.isoformat(),
        "role": "user",
        "status": "active",
        "email_verified": False,
        "display_name": body.username,
        "bio": "",
        "website": "",
        "is_private": False,
        "created_at": datetime.now(timezone.utc),
    }

    try:
        await db.users.insert_one(doc)
    except DuplicateKeyError:
        raise HTTPException(409, "Email or username already in use")

    await _issue_code(db, email, "registration")
    return {
        "message": "A verification code has been sent to your email.",
        "email": email,
    }


@router.post("/verify-email", response_model=TokenOut)
async def verify_email(body: EmailCodeIn, db=Depends(get_db)):
    email = body.email.lower()

    valid = await _check_code(db, email, "registration", body.code)
    if not valid:
        raise HTTPException(400, "Invalid or expired verification code")

    result = await db.users.update_one(
        {"email": email, "email_verified": False},
        {"$set": {"email_verified": True, "email_verified_at": datetime.now(timezone.utc)}},
    )
    if result.modified_count != 1:
        raise HTTPException(400, "Account not found or already verified")

    user = await db.users.find_one({"email": email})
    return _tokens(str(user["_id"]))


@router.post("/resend-verification")
async def resend_verification(body: EmailIn, db=Depends(get_db)):
    email = body.email.lower()
    user = await db.users.find_one(
        {"email": email, "email_verified": False},
        {"_id": 1},
    )
    if user:
        await _issue_code(db, email, "registration")

    return {"message": "If the account needs verification, a code will be sent."}


@router.post("/login", response_model=TokenOut)
async def login(
    form: OAuth2PasswordRequestForm = Depends(),
    db=Depends(get_db),
):
    user = await db.users.find_one({"email": form.username.lower()})

    if not user or not verify_password(form.password, user["password_hash"]):
        raise HTTPException(401, "Incorrect email or password")

    if user.get("status") != "active":
        raise HTTPException(403, "Account not available")

    if user.get("email_verified") is False:
        raise HTTPException(403, "Please verify your email before signing in")

    return _tokens(str(user["_id"]))


@router.post("/forgot-password")
async def forgot_password(body: EmailIn, db=Depends(get_db)):
    email = body.email.lower()
    user = await db.users.find_one({"email": email}, {"_id": 1})

    if user:
        await _issue_code(db, email, "password_reset")

    return {
        "message": "If an account exists for this email, a password reset code will be sent."
    }


@router.post("/reset-password")
async def reset_password(body: ResetPasswordIn, db=Depends(get_db)):
    email = body.email.lower()

    valid = await _check_code(db, email, "password_reset", body.code)
    if not valid:
        raise HTTPException(400, "Invalid or expired password reset code")

    result = await db.users.update_one(
        {"email": email},
        {"$set": {
            "password_hash": hash_password(body.new_password),
            "password_changed_at": datetime.now(timezone.utc),
        }},
    )

    if result.modified_count != 1:
        raise HTTPException(400, "Unable to reset password")

    return {"message": "Password reset successfully. You can now sign in."}


@router.post("/refresh", response_model=TokenOut)
async def refresh(body: RefreshIn, db=Depends(get_db)):
    payload = decode_token(body.refresh_token, expected_type="refresh")
    from app.utils.mongo import oid

    user = await db.users.find_one(
        {"_id": oid(payload["sub"]), "status": "active"},
        {"_id": 1, "email_verified": 1},
    )
    if not user or user.get("email_verified") is False:
        raise HTTPException(401, "Account not available")

    return _tokens(str(user["_id"]))


@router.get("/me")
async def me(user=Depends(get_current_user)):
    out = ser(user)
    out.pop("password_hash", None)
    return out
