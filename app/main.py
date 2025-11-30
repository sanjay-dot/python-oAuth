from fastapi import FastAPI, Depends
from sqlalchemy import text
from app.db.session import get_db
from app.core.security import hash_password, verify_password, create_access_token
from app.api.deps.auth import router as auth_router
from app.api.deps.auth_refresh import router as refresh_router

app = FastAPI()

app.include_router(auth_router)
app.include_router(refresh_router)

@app.get("/test-db")
def test_db(db=Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "connected"}


@app.get("/test-security")
def test_security():
    hashed = hash_password("sanju")
    valid = verify_password("hello123", hashed)
    token = create_access_token({"sub": "testing"})

    return {
        "hashed_password": hashed,
        "password_check": valid,
        "sample_token": token
    }