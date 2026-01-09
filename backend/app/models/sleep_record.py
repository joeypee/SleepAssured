from sqlalchemy import Column, Integer, Float, DateTime, String, ForeignKey, Index
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.database import Base


class SleepRecord(Base):
    """Sleep record from WHOOP or manual entry."""
    
    __tablename__ = "sleep_records"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Date of sleep (the night this record represents)
    date = Column(DateTime, nullable=False, index=True)
    
    # Sleep metrics from WHOOP
    duration_hours = Column(Float, nullable=False)  # Total sleep duration in hours
    efficiency = Column(Float, nullable=False)  # Sleep efficiency (0.0 to 1.0)
    awakenings_count = Column(Integer, default=0)  # Number of awakenings
    
    # Sleep timing
    sleep_start = Column(DateTime, nullable=True)  # When sleep began
    sleep_end = Column(DateTime, nullable=True)  # When sleep ended
    
    # Source tracking
    source = Column(String, default="whoop", nullable=False)  # "whoop" or "manual"
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="sleep_records")
    
    # Index for efficient queries (user + date)
    __table_args__ = (
        Index('ix_sleep_records_user_date', 'user_id', 'date', unique=True),
    )
