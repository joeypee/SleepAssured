from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
import os

# Use SQLite for local testing if DATABASE_URL points to SQLite, otherwise use PostgreSQL
if os.getenv("DATABASE_URL", "").startswith("sqlite"):
    from app.db.database_sqlite import engine, Base
else:
    from app.db.database import engine, Base

# Import API routers
from app.api import auth, cbti, webhooks, users

# Create tables (in production, use migrations)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="SleepAssured API",
    description="CBT-I sleep therapy app with WHOOP integration",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url] if settings.environment == "development" else [],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(users.router, prefix=settings.api_v1_prefix)
app.include_router(auth.router, prefix=settings.api_v1_prefix)
app.include_router(cbti.router, prefix=settings.api_v1_prefix)
app.include_router(webhooks.router, prefix=settings.api_v1_prefix)


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {
        "status": "ok",
        "environment": settings.environment
    }
