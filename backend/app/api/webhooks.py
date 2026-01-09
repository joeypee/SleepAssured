"""WHOOP webhook endpoints."""
from fastapi import APIRouter, Request, HTTPException, Header, Depends
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional
from app.db.database import get_db
from app.models import User, WHOOPConnection, SleepRecord
from app.services.whoop import WHOOPClient

router = APIRouter(prefix="/webhooks", tags=["webhooks"])
whoop_client = WHOOPClient()


@router.post("/whoop/sleep")
async def whoop_sleep_webhook(
    request: Request,
    db: Session = Depends(get_db),
    x_whoop_signature: Optional[str] = Header(None, alias="X-WHOOP-Signature")
):
    """
    Handle WHOOP webhook for new sleep data.
    WHOOP will POST here when new sleep data is available.
    """
    # Get raw payload for signature verification
    payload_bytes = await request.body()
    payload = await request.json()
    
    # Verify webhook signature (if configured)
    if x_whoop_signature:
        if not whoop_client.verify_webhook_signature(payload_bytes, x_whoop_signature):
            raise HTTPException(status_code=401, detail="Invalid webhook signature")
    
    # Extract user identifier from webhook
    # WHOOP webhook structure may vary - adjust based on actual format
    whoop_user_id = payload.get("user_id") or payload.get("userId")
    if not whoop_user_id:
        raise HTTPException(status_code=400, detail="Missing user_id in webhook")
    
    # Find user by WHOOP connection
    connection = db.query(WHOOPConnection).filter(
        WHOOPConnection.whoop_user_id == str(whoop_user_id)
    ).first()
    
    if not connection:
        # Log unconnected webhook (user hasn't connected yet)
        # In production, you might want to queue this for later processing
        raise HTTPException(status_code=404, detail="User not found for WHOOP user_id")
    
    # Parse sleep data
    try:
        sleep_data = whoop_client.parse_webhook_sleep_data(payload)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to parse sleep data: {str(e)}")
    
    # Check if record already exists (avoid duplicates)
    existing = db.query(SleepRecord).filter(
        SleepRecord.user_id == connection.user_id,
        SleepRecord.date == sleep_data["date"]
    ).first()
    
    if existing:
        # Update existing record
        existing.duration_hours = sleep_data["duration_hours"]
        existing.efficiency = sleep_data["efficiency"]
        existing.awakenings_count = sleep_data["awakenings_count"]
        existing.sleep_start = sleep_data["sleep_start"]
        existing.sleep_end = sleep_data["sleep_end"]
        existing.updated_at = datetime.utcnow()
    else:
        # Create new record
        record = SleepRecord(
            user_id=connection.user_id,
            date=sleep_data["date"],
            duration_hours=sleep_data["duration_hours"],
            efficiency=sleep_data["efficiency"],
            awakenings_count=sleep_data["awakenings_count"],
            sleep_start=sleep_data["sleep_start"],
            sleep_end=sleep_data["sleep_end"],
            source="whoop"
        )
        db.add(record)
    
    db.commit()
    
    return {"status": "ok", "message": "Sleep record processed"}
