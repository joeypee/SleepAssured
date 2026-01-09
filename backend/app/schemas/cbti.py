from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class CBTIAdjustmentCreate(BaseModel):
    """Schema for creating a CBT-I adjustment record."""
    old_window_hours: float
    new_window_hours: float
    avg_efficiency: float
    days_in_window: int
    sleep_records_count: int
    notes: Optional[str] = None


class CBTIAdjustmentResponse(BaseModel):
    """Schema for CBT-I adjustment response."""
    id: int
    user_id: int
    adjustment_date: datetime
    old_window_hours: float
    new_window_hours: float
    avg_efficiency: float
    days_in_window: int
    sleep_records_count: int
    notes: Optional[str]
    
    class Config:
        from_attributes = True
