"""
SCHEMAS — User
--------------
Pydantic models that define the shape of data coming IN (requests)
and going OUT (responses). Part of the Model layer in MVC.
"""
from datetime import datetime
from pydantic import BaseModel, EmailStr, field_validator


# ── Request schemas ───────────────────────────────────────────────────────────

class UserRegisterSchema(BaseModel):
    """Payload for registering a new user."""
    username: str
    email: EmailStr
    password: str

    @field_validator("password")
    @classmethod
    def password_min_length(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        return v


class UserLoginSchema(BaseModel):
    """Payload for authenticating a user."""
    username: str
    password: str


class UserUpdateSchema(BaseModel):
    """Partial-update payload (all fields optional)."""
    username: str | None = None
    email: EmailStr | None = None
    password: str | None = None
    is_active: bool | None = None


# ── Response schemas ──────────────────────────────────────────────────────────

class UserResponseSchema(BaseModel):
    """What we expose to the client — never includes the password."""
    id: int
    username: str
    email: str
    is_active: bool
    is_superuser: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class TokenSchema(BaseModel):
    """JWT token response."""
    access_token: str
    token_type: str = "bearer"


class TokenDataSchema(BaseModel):
    """Decoded token payload."""
    username: str | None = None
