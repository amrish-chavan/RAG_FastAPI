from fastapi import Header, HTTPException, status
from app.core.config import Settings


async def verify_api_key(x_api_key: str = Header(None)):
    if not Settings.REQUIRE_AUTH:
        return
    if not x_api_key or x_api_key not in Settings.API_KEYS:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key"
        )
