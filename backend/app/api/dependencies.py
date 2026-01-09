"""Dependencies for API endpoints."""
from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models import User


def get_current_user(
    user_id: int,  # In production, get from JWT token
    db: Session = Depends(get_db)
) -> User:
    """
    Get current authenticated user.
    
    TODO: Replace with proper JWT authentication.
    For now, accepts user_id as query param (development only).
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user
