"""
VIEW — Auth Router
------------------
Handles HTTP concerns ONLY:
  - Parse and validate the incoming request (FastAPI does this via schemas)
  - Delegate ALL logic to AuthController
  - Return the HTTP response

Views know nothing about database queries or business rules.
"""
from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.user import UserRegisterSchema, UserResponseSchema, TokenSchema
from app.controllers.auth_controller import AuthController

router = APIRouter(prefix="/auth", tags=["Auth"])

# endpoint to register a new user
@router.post(
    "/register",
    response_model=UserResponseSchema,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
)
def register(payload: UserRegisterSchema, db: Session = Depends(get_db)):
    """
    Create a new user account.

    - **username**: unique, max 50 chars
    - **email**: valid email address
    - **password**: minimum 8 characters
    """
    user = AuthController.register_user(db, payload)
    return user

# endpoint to login using form-data and receive a JWT token like access_token and token_type bearer
@router.post(
    "/login",
    response_model=TokenSchema,
    summary="Login and receive a JWT",
)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    """
    Authenticate with **username** + **password** (OAuth2 form).
    Returns a Bearer JWT to use on protected endpoints.
    """
    return AuthController.login_user(db, form_data.username, form_data.password)
