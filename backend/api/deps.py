from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from ..db import SessionLocal
from ..core.security import decode_token
from ..models import User


reusable_oauth2 = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


# DB session


def get_db():
db = SessionLocal()
try:
yield db
finally:
db.close()


# Auth current user


def get_current_user(db: Session = Depends(get_db), token: str = Depends(reusable_oauth2)) -> User:
sub = decode_token(token)
if not sub:
raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
user = db.query(User).filter(User.email == sub).first()
if not user:
raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
return user