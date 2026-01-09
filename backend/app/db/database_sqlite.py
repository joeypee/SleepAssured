"""
SQLite database setup for local testing without PostgreSQL.
Use this by importing database_sqlite instead of database in main.py
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.config import settings

# Use SQLite for local testing
engine = create_engine(
    "sqlite:///./sleepassured.db",
    connect_args={"check_same_thread": False},
    echo=settings.environment == "development"
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """Dependency for getting database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Import all models so they're registered with Base
from app.models import User, WHOOPConnection, SleepRecord, CBTIAdjustment
