from datetime import date
from pydantic import BaseModel, EmailStr, Field


class RegisterIn(BaseModel):
    email: EmailStr
    username: str = Field(pattern=r"^[a-z0-9._]{3,30}$")
    password: str = Field(min_length=8, max_length=72)
    date_of_birth: date


class RefreshIn(BaseModel):
    refresh_token: str


class TokenOut(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class EmailCodeIn(BaseModel):
    email: EmailStr
    code: str = Field(pattern=r"^[0-9]{6}$")


class EmailIn(BaseModel):
    email: EmailStr


class ResetPasswordIn(BaseModel):
    email: EmailStr
    code: str = Field(pattern=r"^[0-9]{6}$")
    new_password: str = Field(min_length=8, max_length=72)
