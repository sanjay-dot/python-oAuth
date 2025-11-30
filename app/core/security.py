from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import jwt, JWTError
from passlib.context import CryptContext
from app.core.config import settings
import secrets
import bcrypt
import hashlib

# bcrypt hashing context
# pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

# ------------------------
# PASSWORD HASHING
# ------------------------

def hash_password(password: str) -> str:
    hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
    return hashed.decode("utf-8")   # store as normal text

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(
        plain_password.encode("utf-8"),
        hashed_password.encode("utf-8")
    )

# ------------------------
# JWT TOKEN CREATION
# ------------------------

def create_access_token(data: dict, expires_minutes: int = None):
    to_encode = data.copy()

    expires_minutes = expires_minutes or settings.ACCESS_TOKEN_EXPIRE_MINUTES
    expire = datetime.now(timezone.utc) + timedelta(minutes=expires_minutes)

    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm="HS256"
    )
    return encoded_jwt

# ------------------------
# JWT TOKEN VERIFICATION
# ------------------------

def decode_access_token(token: str):
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=["HS256"]
        )
        return payload
    except JWTError:
        return None

def create_refresh_token():
    token = secrets.token_urlsafe(32)
    expires = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    return token, expires

def create_refresh_token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()