from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from schemas.user import UserCreate, UserOut
from crud.create_user import create_user,get_user_by_email,authenticate_user
from app.core.security import create_access_token,create_refresh_token
from crud.create_refresh_token import save_refresh_token

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/register", response_model=UserOut)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    existing = get_user_by_email(db, user_in.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered."
        )
    
    user = create_user(db, user_in.email, user_in.password)
    return user


@router.post("/login")
def login(user_in: UserCreate, db: Session = Depends(get_db)):
    user = authenticate_user(db, user_in.email, user_in.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password."
        )
    
    access_token = create_access_token({"sub": user.email})
    refresh_token, expires_at = create_refresh_token()
    save_refresh_token(db, user.id, refresh_token, expires_at)

    return {"access_token": access_token,"refresh_token": refresh_token,"token_type": "bearer"}
