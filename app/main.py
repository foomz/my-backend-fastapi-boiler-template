"""
Application entry point.

MVC wiring:
  Models      → app/models/      (ORM) + app/schemas/  (Pydantic)
  Views       → app/views/       (FastAPI routers — HTTP layer only)
  Controllers → app/controllers/ (business logic, no HTTP objects)
  Core        → app/core/        (security utils, shared dependencies)
"""
from contextlib import asynccontextmanager # import asynccontextmanager to manage application lifespan events (startup/shutdown)
from fastapi import FastAPI # import FastAPI to create the main application instance
from fastapi.middleware.cors import CORSMiddleware # import CORSMiddleware to handle Cross-Origin Resource Sharing for the API

from app.config import settings # Import application settings from config module
from app.database import Base, engine, check_db_connection # Import database setup and connection check
from app.views import auth_router, user_router # Import routers to include in the main app

# Register all ORM models with SQLAlchemy metadata before create_all
import app.models  # noqa: F401 # Ensure all models are imported so they are registered with SQLAlchemy's metadata


@asynccontextmanager # Define an asynchronous context manager to handle application lifespan events (startup and shutdown)
async def lifespan(app: FastAPI):
    # ── Startup ───────────────────────────────────────────────────────────────
    if not check_db_connection():
        raise RuntimeError("Cannot connect to MySQL. Check your DB_* environment variables.")
    Base.metadata.create_all(bind=engine)
    print("✅  Database connected and tables ready.")
    yield
    # ── Shutdown ──────────────────────────────────────────────────────────────
    print("👋  Application shutting down.")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    lifespan=lifespan,
)

# ── Middleware ────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # Restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routes (Views) ────────────────────────────────────────────────────────────
API_PREFIX = "/api/v1" # e.g /api/v1/auth/login and /api/v1/users/1 for versioning and namespacing
app.include_router(auth_router, prefix=API_PREFIX) # public auth routes (register, login) that don't require authentication

app.include_router(user_router, prefix=API_PREFIX) # protected user routes (list, get, update, delete) that require authentication, accesss_token and token_type bearer once logged in

# public health check route that doesn't require authentication, accesss_token and token_type bearer once logged in
# ── Health check ──────────────────────────────────────────────────────────────
@app.get("/health", tags=["Health"])
def health():
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "database": "connected" if check_db_connection() else "unreachable",
    }
