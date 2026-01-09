from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional


class UserCreate(BaseModel):
    """Schema for creating a new user."""
    email: EmailStr


class UserResponse(BaseModel):
    """Schema for user response."""
    id: int
    email: str
    created_at: datetime
    cbti_started_at: Optional[datetime] = None
    current_bedtime: Optional[datetime] = None
    current_wake_time: Optional[datetime] = None
    current_window_hours: Optional[float] = None
    window_started_at: Optional[datetime] = None
    preferred_wake_time_hour: int
    preferred_wake_time_minute: int
    
    class Config:
        from_attributes = True
