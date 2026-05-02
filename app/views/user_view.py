"""
VIEW — User Router
------------------
Handles HTTP concerns ONLY:
  - Authenticate the caller via `get_current_active_user` dependency
  - Delegate ALL logic to UserController
  - Return the HTTP response

Views know nothing about database queries or business rules.
"""
from fastapi import APIRouter, Depends, status # import APIRouter for defining route groups, Depends for dependency injection, and status for HTTP status codes
from sqlalchemy.orm import Session # import Session for type hinting database sessions in route handlers

from app.database import get_db # import get_db dependency to provide database sessions to route handlers
from app.models.user import User # import User model for type hinting the current authenticated user in route handlers
from app.schemas.user import UserResponseSchema, UserUpdateSchema # import UserResponseSchema for response validation and UserUpdateSchema for request validation in route handlers
from app.controllers.user_controller import UserController # import UserController to delegate business logic for user operations
from app.core.security import get_current_active_user # import get_current_active_user dependency to authenticate and retrieve the current user for protected routes

router = APIRouter(prefix="/users", tags=["Users"]) # Create a router for user-related endpoints, all prefixed with /users and tagged as "Users" for documentation purposes

@router.get( # Define a GET endpoint at /users/me to retrieve the currently authenticated user's information
    "/me",
    response_model=UserResponseSchema,
    summary="Get the currently authenticated user",
)
def get_me(current_user: User = Depends(get_current_active_user)):
    return current_user


@router.get( # Define a GET endpoint at /users/ to retrieve a paginated list of users, protected by authentication
    "/",
    response_model=list[UserResponseSchema],
    summary="List all users",
)
def list_users( 
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_active_user),
):
    return UserController.get_all(db, skip=skip, limit=limit)


@router.get( # Define a GET endpoint at /users/{user_id} to retrieve a single user by their ID, protected by authentication
    "/{user_id}",
    response_model=UserResponseSchema,
    summary="Get a user by ID",
)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_active_user),
):
    return UserController.get_by_id(db, user_id)


@router.patch( # Define a PATCH endpoint at /users/{user_id} to partially update a user's information, protected by authentication
    "/{user_id}",
    response_model=UserResponseSchema,
    summary="Partially update a user",
)
def update_user(
    user_id: int,
    payload: UserUpdateSchema,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_active_user),
):
    return UserController.update(db, user_id, payload)


@router.delete( # Define a DELETE endpoint at /users/{user_id} to delete a user by their ID, protected by authentication
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a user by ID",
)
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_active_user),
):
    UserController.delete(db, user_id)
