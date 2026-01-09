"""WHOOP OAuth authentication endpoints."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.db.database import get_db
from app.models import User, WHOOPConnection
from app.services.whoop import WHOOPClient
from app.config import settings
from app.schemas.whoop import WHOOPConnectionResponse

router = APIRouter(prefix="/auth", tags=["auth"])
whoop_client = WHOOPClient()


@router.get("/whoop/authorize")
async def authorize_whoop(
    user_id: int = Query(..., description="User ID (temporary - use JWT in production)"),
    db: Session = Depends(get_db)
):
    """
    Initiate WHOOP OAuth flow.
    Returns authorization URL to redirect user to.
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Generate state token (in production, use secure random token)
    state = f"{user_id}_{datetime.utcnow().timestamp()}"
    
    auth_url = whoop_client.get_authorization_url(
        redirect_uri=settings.whoop_redirect_uri,
        state=state
    )
    
    return {"authorization_url": auth_url, "state": state}


@router.get("/whoop/callback")
async def whoop_callback(
    code: str = Query(..., description="Authorization code"),
    state: str = Query(..., description="State token"),
    db: Session = Depends(get_db)
):
    """
    Handle WHOOP OAuth callback.
    Exchanges code for tokens and stores connection.
    """
    # Extract user_id from state (in production, validate state properly)
    try:
        user_id = int(state.split("_")[0])
    except (ValueError, IndexError):
        raise HTTPException(status_code=400, detail="Invalid state token")
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Exchange code for tokens
    try:
        token_response = await whoop_client.exchange_code_for_token(
            code=code,
            redirect_uri=settings.whoop_redirect_uri
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Token exchange failed: {str(e)}")
    
    # Calculate token expiration
    expires_in = token_response.get("expires_in", 3600)
    expires_at = datetime.utcnow() + timedelta(seconds=expires_in)
    
    # Store or update connection
    connection = db.query(WHOOPConnection).filter(WHOOPConnection.user_id == user.id).first()
    
    if connection:
        # Update existing connection
        connection.access_token = token_response["access_token"]
        connection.refresh_token = token_response["refresh_token"]
        connection.expires_at = expires_at
        connection.updated_at = datetime.utcnow()
    else:
        # Create new connection
        connection = WHOOPConnection(
            user_id=user.id,
            access_token=token_response["access_token"],
            refresh_token=token_response["refresh_token"],
            expires_at=expires_at,
            whoop_user_id=token_response.get("user_id")  # If provided by WHOOP
        )
        db.add(connection)
    
    db.commit()
    db.refresh(connection)
    
    return {
        "status": "connected",
        "connection": WHOOPConnectionResponse.model_validate(connection)
    }
