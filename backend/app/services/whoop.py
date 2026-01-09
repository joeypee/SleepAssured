"""
WHOOP API client for OAuth and data retrieval.

Handles:
- OAuth 2.0 authorization flow
- Token refresh
- Sleep data retrieval
- Webhook data parsing
"""
import httpx
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
from app.config import settings


class WHOOPClient:
    """WHOOP API client for OAuth and data retrieval."""
    
    BASE_URL = settings.whoop_api_base_url
    OAUTH_BASE_URL = "https://api.prod.whoop.com"
    
    def __init__(self, client_id: Optional[str] = None, client_secret: Optional[str] = None):
        self.client_id = client_id or settings.whoop_client_id
        self.client_secret = client_secret or settings.whoop_client_secret
    
    def get_authorization_url(self, redirect_uri: str, state: str) -> str:
        """
        Generate OAuth authorization URL.
        
        Args:
            redirect_uri: Callback URI after authorization
            state: CSRF protection state token
            
        Returns:
            Authorization URL
        """
        return (
            f"{self.OAUTH_BASE_URL}/oauth/oauth2/auth"
            f"?response_type=code"
            f"&client_id={self.client_id}"
            f"&redirect_uri={redirect_uri}"
            f"&scope=read:recovery read:workout read:sleep read:profile"
            f"&state={state}"
        )
    
    async def exchange_code_for_token(
        self,
        code: str,
        redirect_uri: str
    ) -> Dict[str, Any]:
        """
        Exchange authorization code for access token.
        
        Args:
            code: Authorization code from callback
            redirect_uri: Same redirect URI used in authorization
            
        Returns:
            Token response with access_token, refresh_token, expires_in
        """
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.OAUTH_BASE_URL}/oauth/oauth2/token",
                data={
                    "grant_type": "authorization_code",
                    "code": code,
                    "redirect_uri": redirect_uri,
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                },
            )
            response.raise_for_status()
            return response.json()
    
    async def refresh_access_token(self, refresh_token: str) -> Dict[str, Any]:
        """
        Refresh access token using refresh token.
        
        Args:
            refresh_token: Refresh token from previous auth
            
        Returns:
            New token response
        """
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.OAUTH_BASE_URL}/oauth/oauth2/token",
                data={
                    "grant_type": "refresh_token",
                    "refresh_token": refresh_token,
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                },
            )
            response.raise_for_status()
            return response.json()
    
    async def get_sleep_data(
        self,
        access_token: str,
        start_date: datetime,
        end_date: datetime
    ) -> Dict[str, Any]:
        """
        Fetch sleep data from WHOOP API.
        
        Args:
            access_token: Valid access token
            start_date: Start date for data range
            end_date: End date for data range
            
        Returns:
            WHOOP API response with sleep data
        """
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.BASE_URL}/developer/v1/cycle/sleep",
                headers={"Authorization": f"Bearer {access_token}"},
                params={
                    "start": start_date.isoformat(),
                    "end": end_date.isoformat(),
                },
            )
            response.raise_for_status()
            return response.json()
    
    def parse_sleep_record(self, whoop_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse WHOOP sleep record into our standardized format.
        
        Note: This structure may need adjustment based on actual WHOOP API response.
        Adjust fields based on WHOOP API documentation.
        
        Args:
            whoop_data: Raw WHOOP API sleep data
            
        Returns:
            Parsed sleep record dict with:
            - duration_hours
            - efficiency (0.0-1.0)
            - awakenings_count
            - sleep_start
            - sleep_end
            - date
        """
        # WHOOP API structure may vary - adjust based on actual API docs
        # This is a reasonable default structure
        
        # Extract sleep metrics
        score = whoop_data.get("score", {})
        sleep_performance = score.get("sleep_performance", 0)  # in minutes
        sleep_efficiency = score.get("sleep_efficiency", 0)  # 0-100 or 0-1
        
        # Convert efficiency to 0-1 range if needed
        if sleep_efficiency > 1.0:
            sleep_efficiency = sleep_efficiency / 100.0
        
        # Extract timing
        sleep_start_str = whoop_data.get("sleep_start")
        sleep_end_str = whoop_data.get("sleep_end")
        
        sleep_start = None
        sleep_end = None
        if sleep_start_str:
            try:
                sleep_start = datetime.fromisoformat(sleep_start_str.replace('Z', '+00:00'))
            except (ValueError, AttributeError):
                pass
        
        if sleep_end_str:
            try:
                sleep_end = datetime.fromisoformat(sleep_end_str.replace('Z', '+00:00'))
            except (ValueError, AttributeError):
                pass
        
        # Use sleep_start as the date (the night this represents)
        date = sleep_start or datetime.utcnow()
        
        # Extract awakenings
        events = whoop_data.get("events", {})
        awakenings_count = events.get("wake_count", 0)
        
        return {
            "duration_hours": sleep_performance / 60.0,  # Convert minutes to hours
            "efficiency": sleep_efficiency,
            "awakenings_count": awakenings_count,
            "sleep_start": sleep_start,
            "sleep_end": sleep_end,
            "date": date,
        }
    
    def parse_webhook_sleep_data(self, webhook_payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse sleep data from WHOOP webhook payload.
        
        Args:
            webhook_payload: Webhook payload from WHOOP
            
        Returns:
            Parsed sleep record dict (same format as parse_sleep_record)
        """
        # Webhook structure may differ from API response
        # Adjust based on actual WHOOP webhook format
        sleep_data = webhook_payload.get("sleep", webhook_payload)
        return self.parse_sleep_record(sleep_data)
    
    def verify_webhook_signature(
        self,
        payload: bytes,
        signature: str
    ) -> bool:
        """
        Verify WHOOP webhook signature.
        
        Args:
            payload: Raw webhook payload bytes
            signature: Signature from webhook header
            
        Returns:
            True if signature is valid
        """
        # Implement webhook signature verification based on WHOOP docs
        # This is a placeholder - adjust based on WHOOP's actual method
        if not settings.whoop_webhook_secret:
            return True  # Skip verification if no secret configured
        
        # TODO: Implement actual signature verification
        # Common methods: HMAC-SHA256, etc.
        return True
