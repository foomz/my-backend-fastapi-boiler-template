"""
CONTROLLER — UserController
----------------------------
Handles all business logic for user management:
  - get_all        : paginated list
  - get_by_id      : single user lookup
  - update         : partial update
  - delete         : soft/hard delete

Controllers own the business rules. Views (routers) call these methods
and simply return whatever the controller produces.
"""
from sqlalchemy.orm import Session # import Session for type hinting database sessions in controller methods
from fastapi import HTTPException, status # import HTTPException and status for error handling and response status codes

from app.models.user import User # import the User model for database interactions
from app.schemas.user import UserUpdateSchema # import the UserUpdateSchema for validating update payloads
from app.core.security import hash_password # import the hash_password function to securely hash user passwords when updating

class UserController: ## Define a controller class to encapsulate user-related business logic

    # Retrieve a paginated list of users from the database
    @staticmethod 
    def get_all(db: Session, skip: int = 0, limit: int = 100) -> list[User]:
        return db.query(User).offset(skip).limit(limit).all()

    # Retrieve a single user by their ID, raising a 404 error if not found
    @staticmethod
    def get_by_id(db: Session, user_id: int) -> User:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User with id={user_id} not found",
            )
        return user

    # Update a user's information, including hashing the password if it is changed
    @staticmethod
    def update(db: Session, user_id: int, payload: UserUpdateSchema) -> User:
        user = UserController.get_by_id(db, user_id)
        update_data = payload.model_dump(exclude_unset=True)

        # Hash the password if it is being changed
        if "password" in update_data:
            update_data["hashed_password"] = hash_password(update_data.pop("password"))

        for field, value in update_data.items():
            setattr(user, field, value)

        db.commit()
        db.refresh(user)
        return user

    # Delete a user from the database, raising a 404 error if the user does not exist
    @staticmethod
    def delete(db: Session, user_id: int) -> None:
        user = UserController.get_by_id(db, user_id)
        db.delete(user)
        db.commit()
