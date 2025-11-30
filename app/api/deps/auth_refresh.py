from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from datetime import datetime, timezone, timedelta
from crud.create_refresh_token import (get_refresh_token,rotate_refresh_token)
from app.core.security import (
    create_access_token,
    create_refresh_token,
    create_refresh_token_hash,
)

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/refresh")
def refresh_token(refresh_token: str, db: Session = Depends(get_db)):
    print("RAW TOKEN:", refresh_token)

    db_token = get_refresh_token(db, refresh_token)
    print("DB TOKEN:", db_token)

    if not db_token:
        raise HTTPException(status_code=400, detail="Invalid refresh token")

    if db_token.revoked:
        raise HTTPException(status_code=400, detail="Token revoked")

    now = datetime.utcnow()
    if db_token.expires_at.replace(tzinfo=None) < now:
        raise HTTPException(status_code=400, detail="Token expired")

    # ROTATE refresh token
    new_refresh = create_refresh_token()
    new_token_obj = rotate_refresh_token(db, db_token, new_refresh)

    # issue new access token
    access = create_access_token({"sub": str(db_token.user_id)})

    return {
        "access_token": access,
        "refresh_token": new_refresh
    }
