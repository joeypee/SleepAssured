from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class WHOOPConnectionResponse(BaseModel):
    """Schema for WHOOP connection response."""
    id: int
    user_id: int
    whoop_user_id: Optional[str]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
