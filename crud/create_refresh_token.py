from sqlalchemy.orm import Session
from app.models.token import RefreshToken
from datetime import datetime, timezone,timedelta

def save_refresh_token(db: Session, user_id: int, token_hash: str, expires_at):
    db_token = RefreshToken(
        token_hash=token_hash,
        user_id=user_id,
        expires_at=expires_at
    )
    db.add(db_token)
    db.commit()
    db.refresh(db_token)
    return db_token

def get_refresh_token(db: Session, refresh_token: str):
    print(refresh_token)
    return db.query(RefreshToken).filter(RefreshToken.token_hash == refresh_token).first()

def delete_refresh_token(db: Session, token_hash: str):
    t = get_refresh_token(db, token_hash)
    if t:
        db.delete(t)
        db.commit()


def revoke_refresh_token(db: Session, token_obj: RefreshToken):
    token_obj.revoked = True
    db.commit()

def rotate_refresh_token(db: Session, old_token: RefreshToken, new_token: str):
    old_token.revoked = True
    db.commit()

    expires = datetime.now(timezone.utc) + timedelta(days=7)
    return save_refresh_token(db, old_token.user_id, new_token, expires)