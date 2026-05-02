# Foomz's FastAPI MVC Boilerplate in Backend

A production-ready FastAPI starter following the **MVC (Model-View-Controller)** pattern,
with MySQL via SQLAlchemy, JWT authentication, and Alembic migrations.

---

## Architecture

```
fastapi-boilerplate/
├── app/
│   ├── main.py                   ← App entry point, middleware, route registration
│   ├── config.py                 ← Settings (pydantic-settings + .env)
│   ├── database.py               ← SQLAlchemy engine, session, health check
│   │
│   ├── models/                   ── M: ORM table definitions (data structure)
│   │   └── user.py
│   │
│   ├── schemas/                  ── M: Pydantic request/response shapes
│   │   └── user.py
│   │
│   ├── controllers/              ── C: Business logic (no HTTP objects)
│   │   ├── auth_controller.py    ←  register, login, token creation
│   │   └── user_controller.py   ←  CRUD operations
│   │
│   ├── views/                    ── V: HTTP layer (routers, no business logic)
│   │   ├── auth_view.py          ←  POST /auth/register, /auth/login
│   │   └── user_view.py         ←  GET/PATCH/DELETE /users
│   │
│   └── core/
│       └── security.py           ← Shared: password hashing, JWT, auth deps
│
├── alembic/                      ← Database migrations
├── alembic.ini
├── requirements.txt
└── .env.example
```

### MVC Responsibilities

| Layer | Directory | Responsibility |
|---|---|---|
| **Model** | `models/` + `schemas/` | Data structure (ORM) and data shape (Pydantic) |
| **View** | `views/` | Parse HTTP request → call Controller → return HTTP response |
| **Controller** | `controllers/` | Business logic, DB operations, raises HTTP exceptions |
| **Core** | `core/` | Shared utilities (security, auth dependencies) |

> **Key rule:** Views never touch the database. Controllers never import `Request` or `Response`.

---

## Quick Start

### 1. Create virtual environment & install dependencies

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Fill in DB_* and SECRET_KEY
```

### 3. Create the MySQL database

```sql
CREATE DATABASE fastapi_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 4. Run migrations (recommended) or let app auto-create tables

```bash
# Option A – Alembic
alembic revision --autogenerate -m "initial"
alembic upgrade head

# Option B – auto-create on startup (dev only, tables created automatically)
```

### 5. Start the server

```bash
uvicorn app.main:app --reload
uvicorn app.main:app --reload --host 192.168.8.119 --port 8000
```

Visit **http://localhost:8000/docs** for the Swagger UI.

---

## API Endpoints

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/health` | ✗ | Health check |
| POST | `/api/v1/auth/register` | ✗ | Register a new user |
| POST | `/api/v1/auth/login` | ✗ | Login and get JWT token |
| GET | `/api/v1/users/me` | ✓ | Get current user |
| GET | `/api/v1/users/` | ✓ | List all users |
| GET | `/api/v1/users/{id}` | ✓ | Get user by ID |
| PATCH | `/api/v1/users/{id}` | ✓ | Update user |
| DELETE | `/api/v1/users/{id}` | ✓ | Delete user |

### Example usage

```bash
# Register
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","email":"alice@example.com","password":"secret123"}'

# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -d "username=alice&password=secret123"

# Authenticated request
curl http://localhost:8000/api/v1/users/me \
  -H "Authorization: Bearer <token>"
```

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DB_HOST` | `localhost` | MySQL host |
| `DB_PORT` | `3306` | MySQL port |
| `DB_USER` | `root` | MySQL user |
| `DB_PASSWORD` | — | MySQL password |
| `DB_NAME` | `fastapi_db` | Database name |
| `SECRET_KEY` | — | JWT signing secret |
| `ALGORITHM` | `HS256` | JWT algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `30` | Token TTL in minutes |
| `DEBUG` | `True` | SQL query logging |


## Add new Table for new Module and Entity Base Model
Ex:
Here's the exact workflow to add a new table following this MVC structure:

1. app/models/your_model.py — Define the ORM table
pythonfrom sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base

class Post(Base):
    __tablename__ = "posts"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    body: Mapped[str] = mapped_column(String(5000), nullable=False)

2. app/models/__init__.py — Register it so SQLAlchemy sees it
pythonfrom app.models.user import User
from app.models.post import Post   # ← add this

__all__ = ["User", "Post"]

3. app/schemas/post.py — Define request/response shapes
pythonfrom pydantic import BaseModel

class PostCreateSchema(BaseModel):
    title: str
    body: str

class PostUpdateSchema(BaseModel):
    title: str | None = None
    body: str | None = None

class PostResponseSchema(BaseModel):
    id: int
    title: str
    body: str
    owner_id: int

    model_config = {"from_attributes": True}

4. app/controllers/post_controller.py — Write the business logic
pythonfrom sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.post import Post
from app.schemas.post import PostCreateSchema, PostUpdateSchema

class PostController:

    @staticmethod
    def get_all(db: Session) -> list[Post]:
        return db.query(Post).all()

    @staticmethod
    def get_by_id(db: Session, post_id: int) -> Post:
        post = db.query(Post).filter(Post.id == post_id).first()
        if not post:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
        return post

    @staticmethod
    def create(db: Session, payload: PostCreateSchema, owner_id: int) -> Post:
        post = Post(**payload.model_dump(), owner_id=owner_id)
        db.add(post)
        db.commit()
        db.refresh(post)
        return post

    @staticmethod
    def update(db: Session, post_id: int, payload: PostUpdateSchema) -> Post:
        post = PostController.get_by_id(db, post_id)
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(post, field, value)
        db.commit()
        db.refresh(post)
        return post

    @staticmethod
    def delete(db: Session, post_id: int) -> None:
        post = PostController.get_by_id(db, post_id)
        db.delete(post)
        db.commit()

5. app/views/post_view.py — Expose the HTTP endpoints
pythonfrom fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.schemas.post import PostCreateSchema, PostUpdateSchema, PostResponseSchema
from app.controllers.post_controller import PostController
from app.core.security import get_current_active_user

router = APIRouter(prefix="/posts", tags=["Posts"])

@router.get("/", response_model=list[PostResponseSchema])
def list_posts(db: Session = Depends(get_db), _: User = Depends(get_current_active_user)):
    return PostController.get_all(db)

@router.post("/", response_model=PostResponseSchema, status_code=status.HTTP_201_CREATED)
def create_post(payload: PostCreateSchema, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    return PostController.create(db, payload, owner_id=current_user.id)

@router.get("/{post_id}", response_model=PostResponseSchema)
def get_post(post_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_active_user)):
    return PostController.get_by_id(db, post_id)

@router.patch("/{post_id}", response_model=PostResponseSchema)
def update_post(post_id: int, payload: PostUpdateSchema, db: Session = Depends(get_db), _: User = Depends(get_current_active_user)):
    return PostController.update(db, post_id, payload)

@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(post_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_active_user)):
    PostController.delete(db, post_id)

6. app/views/__init__.py + app/main.py — Register the new router
In views/__init__.py:
pythonfrom app.views.post_view import router as post_router  # ← add
In main.py:
pythonapp.include_router(post_router, prefix=API_PREFIX)     # ← add

7. Generate and run the migration
bashalembic revision --autogenerate -m "add_posts_table"
alembic upgrade head

Summary checklist
□ models/post.py         ← table definition
□ models/__init__.py     ← register model
□ schemas/post.py        ← request/response shapes
□ controllers/post_controller.py  ← business logic
□ views/post_view.py     ← HTTP endpoints
□ views/__init__.py      ← register router
□ main.py                ← mount router
□ alembic migration      ← sync the DB