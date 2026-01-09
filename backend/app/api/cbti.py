"""CBT-I endpoints for sleep plan and adjustments."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List
from app.db.database import get_db
from app.models import User, SleepRecord, CBTIAdjustment
from app.services.cbti_engine import CBTIEngine
from app.api.dependencies import get_current_user
from app.schemas.sleep import SleepPlanResponse
from app.schemas.cbti import CBTIAdjustmentResponse, CBTIAdjustmentCreate

router = APIRouter(prefix="/cbti", tags=["cbti"])
cbti_engine = CBTIEngine()


@router.get("/plan", response_model=SleepPlanResponse)
async def get_sleep_plan(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get user's current sleep plan (bedtime/wake time).
    This is the core daily instruction.
    """
    if not current_user.current_bedtime or not current_user.current_wake_time:
        # Initialize CBT-I if not started
        await initialize_cbti(current_user, db)
    
    # Calculate next adjustment date
    next_adjustment_date = None
    if current_user.window_started_at:
        next_adjustment_date = current_user.window_started_at + timedelta(days=7)
    
    return SleepPlanResponse(
        bedtime=current_user.current_bedtime,
        wake_time=current_user.current_wake_time,
        window_hours=current_user.current_window_hours,
        days_in_current_window=(
            (datetime.utcnow() - current_user.window_started_at).days
            if current_user.window_started_at else 0
        ),
        next_adjustment_date=next_adjustment_date
    )


@router.post("/adjust")
async def perform_weekly_adjustment(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Perform weekly CBT-I adjustment based on sleep efficiency.
    Called automatically or manually after 7 days.
    """
    if not current_user.window_started_at:
        raise HTTPException(status_code=400, detail="CBT-I not initialized")
    
    days_in_window = (datetime.utcnow() - current_user.window_started_at).days
    if days_in_window < 7:
        raise HTTPException(
            status_code=400,
            detail=f"Only {days_in_window} days in current window. Need 7 days."
        )
    
    # Get sleep records from last 7 days
    week_start = datetime.utcnow() - timedelta(days=7)
    records = db.query(SleepRecord).filter(
        SleepRecord.user_id == current_user.id,
        SleepRecord.date >= week_start
    ).all()
    
    if not records:
        raise HTTPException(status_code=400, detail="No sleep records for adjustment")
    
    # Calculate average efficiency
    record_dicts = [{"efficiency": r.efficiency} for r in records]
    avg_efficiency = cbti_engine.calculate_average_efficiency(record_dicts)
    
    # Calculate new window
    old_window = current_user.current_window_hours
    new_window = cbti_engine.calculate_adjusted_window(old_window, avg_efficiency)
    
    # Update user's sleep window
    current_user.current_window_hours = new_window
    current_user.window_started_at = datetime.utcnow()
    
    # Calculate new bedtime (keeping wake time fixed)
    if not current_user.current_wake_time:
        # Set default wake time if not set
        current_user.current_wake_time = datetime.utcnow().replace(
            hour=current_user.preferred_wake_time_hour,
            minute=current_user.preferred_wake_time_minute,
            second=0,
            microsecond=0
        )
    
    current_user.current_bedtime = current_user.current_wake_time - timedelta(hours=new_window)
    
    # Create adjustment record
    adjustment = CBTIAdjustment(
        user_id=current_user.id,
        old_window_hours=old_window,
        new_window_hours=new_window,
        avg_efficiency=avg_efficiency,
        days_in_window=days_in_window,
        sleep_records_count=len(records)
    )
    db.add(adjustment)
    db.commit()
    
    return {
        "status": "adjusted",
        "old_window_hours": old_window,
        "new_window_hours": new_window,
        "avg_efficiency": avg_efficiency,
        "adjustment": CBTIAdjustmentResponse.model_validate(adjustment)
    }


@router.get("/adjustments", response_model=List[CBTIAdjustmentResponse])
async def get_adjustment_history(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get history of CBT-I adjustments."""
    adjustments = db.query(CBTIAdjustment).filter(
        CBTIAdjustment.user_id == current_user.id
    ).order_by(CBTIAdjustment.adjustment_date.desc()).all()
    
    return [CBTIAdjustmentResponse.model_validate(adj) for adj in adjustments]


async def initialize_cbti(user: User, db: Session):
    """
    Initialize CBT-I for a user.
    Calculates initial sleep window based on recent sleep data.
    """
    # Get sleep records from last 14 days for baseline
    baseline_start = datetime.utcnow() - timedelta(days=14)
    records = db.query(SleepRecord).filter(
        SleepRecord.user_id == user.id,
        SleepRecord.date >= baseline_start
    ).all()
    
    if not records:
        raise HTTPException(
            status_code=400,
            detail="No sleep records available. Connect WHOOP or add manual records first."
        )
    
    # Calculate average sleep duration
    record_dicts = [{"duration_hours": r.duration_hours} for r in records]
    avg_duration = cbti_engine.calculate_average_duration(record_dicts)
    
    # Get preferred wake time
    preferred_wake_time = datetime.utcnow().replace(
        hour=user.preferred_wake_time_hour,
        minute=user.preferred_wake_time_minute,
        second=0,
        microsecond=0
    )
    
    # Calculate initial sleep window
    bedtime, wake_time = cbti_engine.calculate_initial_sleep_window(
        avg_duration,
        preferred_wake_time
    )
    
    # Update user
    user.cbti_started_at = datetime.utcnow()
    user.current_bedtime = bedtime
    user.current_wake_time = wake_time
    user.current_window_hours = (wake_time - bedtime).total_seconds() / 3600
    user.window_started_at = datetime.utcnow()
    
    db.commit()
