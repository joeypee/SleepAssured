from sqlalchemy import Column, Integer, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.database import Base


class CBTIAdjustment(Base):
    """History of CBT-I sleep window adjustments."""
    
    __tablename__ = "cbti_adjustments"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Adjustment details
    adjustment_date = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    # Window changes
    old_window_hours = Column(Float, nullable=False)
    new_window_hours = Column(Float, nullable=False)
    
    # Metrics that triggered adjustment
    avg_efficiency = Column(Float, nullable=False)  # Average efficiency over the period
    days_in_window = Column(Integer, nullable=False)  # Days in the previous window
    sleep_records_count = Column(Integer, nullable=False)  # Number of records used
    
    # Optional notes
    notes = Column(Text, nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="adjustments")
