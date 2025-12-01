# backend/api/auth_routes.py
# ============================================================
# 🔐 Authentification JWT – Version stable compatible tests
# ============================================================

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import bcrypt
import jwt
from pydantic import BaseModel

from backend.db import get_db
from backend.models import User
from backend.core.config import settings

router = APIRouter(prefix="/api/auth", tags=["auth"])

# ============================================================
# ⚙️ Config
# ============================================================
SECRET_KEY = getattr(settings, "SECRET_KEY", "CHANGEMOI_SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60


# ============================================================
# 📦 Schémas
# ============================================================
class RegisterUser(BaseModel):
    email: str
    password: str


class LoginUser(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ============================================================
# 🔧 Utils
# ============================================================
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode()


def verify_password(password: str, hash: str) -> bool:
    return bcrypt.checkpw(password.encode("utf-8"), hash.encode())


def create_token(user_id: int) -> str:
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": str(user_id), "exp": expire}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")


def get_current_user(db: Session = Depends(get_db), token: str | None = None):
    if not token:
        raise HTTPException(status_code=401, detail="Missing token")
    data = decode_token(token)
    user = db.get(User, int(data["sub"]))
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user


# ============================================================
# 🧪 Register
# ============================================================
@router.post("/register", response_model=TokenResponse)
def register(data: RegisterUser, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        email=data.email,
        hashed_password=hash_password(data.password),
        is_active=True,
        created_at=datetime.utcnow(),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_token(user.id)
    return TokenResponse(access_token=token)


# ============================================================
# 🔑 Login
# ============================================================
@router.post("/login", response_model=TokenResponse)
def login(data: LoginUser, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()
    if not user or not verify_password(data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_token(user.id)
    return TokenResponse(access_token=token)


# ============================================================
# 👤 /me
# ============================================================
@router.get("/me")
def me(current=Depends(get_current_user)):
    return {
        "id": current.id,
        "email": current.email,
        "is_active": current.is_active,
    }
