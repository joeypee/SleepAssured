from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class SleepRecordCreate(BaseModel):
    """Schema for creating a sleep record."""
    date: datetime
    duration_hours: float
    efficiency: float
    awakenings_count: int = 0
    sleep_start: Optional[datetime] = None
    sleep_end: Optional[datetime] = None
    source: str = "whoop"


class SleepRecordResponse(BaseModel):
    """Schema for sleep record response."""
    id: int
    user_id: int
    date: datetime
    duration_hours: float
    efficiency: float
    awakenings_count: int
    sleep_start: Optional[datetime]
    sleep_end: Optional[datetime]
    source: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class SleepPlanResponse(BaseModel):
    """Schema for daily sleep plan (bedtime/wake time)."""
    bedtime: datetime
    wake_time: datetime
    window_hours: float
    days_in_current_window: int
    next_adjustment_date: Optional[datetime] = None
