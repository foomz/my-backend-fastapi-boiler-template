"""
CONTROLLER — AuthController
----------------------------
Handles all business logic for authentication:
  - register_user   : validate uniqueness, hash password, persist
  - login_user      : verify credentials, issue JWT

Controllers receive validated data from Views (routers) and interact
with Models (ORM) directly. They never touch HTTP request/response objects.
"""
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.user import User
from app.schemas.user import UserRegisterSchema, TokenSchema
from app.core.security import hash_password, verify_password, create_access_token


class AuthController:

    @staticmethod
    def register_user(db: Session, payload: UserRegisterSchema) -> User:
        """Create a new user after checking for duplicate username / email."""
        if db.query(User).filter(User.username == payload.username).first():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Username is already taken",
            )
        if db.query(User).filter(User.email == payload.email).first():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email is already registered",
            )

        user = User(
            username=payload.username,
            email=payload.email,
            hashed_password=hash_password(payload.password),
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def login_user(db: Session, username: str, password: str) -> TokenSchema:
        """Authenticate credentials and return a signed JWT."""
        user = db.query(User).filter(User.username == username).first()

        if not user or not verify_password(password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive",
            )

        token = create_access_token(data={"sub": user.username})
        return TokenSchema(access_token=token)
