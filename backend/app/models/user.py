from sqlalchemy import Column, Integer, String, DateTime, Float, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.database import Base


class User(Base):
    """User model for CBT-I therapy participants."""
    
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # CBT-I state
    cbti_started_at = Column(DateTime, nullable=True)
    current_bedtime = Column(DateTime, nullable=True)  # Target bedtime
    current_wake_time = Column(DateTime, nullable=True)  # Target wake time
    current_window_hours = Column(Float, nullable=True)  # Current sleep window in hours
    window_started_at = Column(DateTime, nullable=True)  # When current window was set
    
    # User preferences
    preferred_wake_time_hour = Column(Integer, default=6)  # Default 6 AM
    preferred_wake_time_minute = Column(Integer, default=0)
    
    # Relationships
    whoop_connection = relationship(
        "WHOOPConnection", 
        back_populates="user", 
        uselist=False,
        cascade="all, delete-orphan"
    )
    sleep_records = relationship(
        "SleepRecord", 
        back_populates="user",
        cascade="all, delete-orphan",
        order_by="desc(SleepRecord.date)"
    )
    adjustments = relationship(
        "CBTIAdjustment", 
        back_populates="user",
        cascade="all, delete-orphan",
        order_by="desc(CBTIAdjustment.adjustment_date)"
    )
