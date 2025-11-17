#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🔐 Auth Routes — Délice’Go (FastAPI + JWT + SQLAlchemy)
------------------------------------------------------------
✓ /api/auth/register — inscription client
✓ /api/auth/login    — authentification (JWT, JSON body)
✓ /api/auth/me       — profil utilisateur (via token)
------------------------------------------------------------
Compatible avec :
 - frontend React (App.jsx + Login.jsx + Register.jsx)
 - tests pytest (test_auth_routes.py)
============================================================
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from backend.db import get_db
from backend.models.user import User
from backend.schemas.user import UserCreate, UserOut, Token
from backend.config import settings

# ============================================================
# 🔧 Configuration du routeur
# ============================================================
router = APIRouter(prefix="/api/auth", tags=["auth"])

# ============================================================
# ⚙️ Configuration sécurité / JWT
# ============================================================
SECRET_KEY = settings.SECRET_KEY
ALGORITHM = settings.ALGORITHM
ACCESS_TOKEN_EXPIRE_MINUTES = getattr(
    settings, "ACCESS_TOKEN_EXPIRE_MINUTES", 60 * 24
)  # défaut = 24h

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
# NB: on garde OAuth2PasswordBearer pour la lecture du header "Authorization: Bearer ..."
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

# ============================================================
# 🔧 Fonctions utilitaires
# ============================================================
def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Vérifie qu’un mot de passe correspond à son hash."""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Retourne le hash sécurisé d’un mot de passe."""
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Crée un JWT signé avec date d’expiration."""
    to_encode = data.copy()
    expire = datetime.utcnow() + (
        expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    """Récupère un utilisateur via son email."""
    return db.query(User).filter(User.email == email).first()

# ============================================================
# 📥 Schéma de login (JSON)
# ============================================================
class LoginRequest(BaseModel):
    email: EmailStr
    password: str

# ============================================================
# 🧩 Inscription utilisateur
# ============================================================
@router.post("/register", response_model=UserOut, status_code=201)
def register_user(user_in: UserCreate, db: Session = Depends(get_db)):
    """
    Crée un nouvel utilisateur standard :
    - email unique
    - mot de passe hashé
    - rôle par défaut : 'user'
    """
    existing = get_user_by_email(db, user_in.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Un compte existe déjà avec cet email.",
        )

    user = User(
        email=user_in.email,
        password_hash=get_password_hash(user_in.password),
        full_name=user_in.full_name,
        city=user_in.city,
        phone=user_in.phone,
        role="user",
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

# ============================================================
# 🔓 Connexion utilisateur
# ============================================================
@router.post("/login", response_model=Token)
def login_user(payload: LoginRequest, db: Session = Depends(get_db)):
    """
    Authentifie l’utilisateur et renvoie un JWT.
    Corps attendu : { "email": "...", "password": "..." }
    """
    user = get_user_by_email(db, payload.email)

    # Vérifie que l’utilisateur existe et que le mot de passe est valide
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe incorrect.",
        )

    # Vérifie si le compte est actif
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Ce compte est désactivé. Contactez un administrateur.",
        )

    # Génère le JWT (on encode l'email en 'sub' pour simplifier /me)
    access_token = create_access_token({"sub": user.email})
    user.last_login = datetime.utcnow()
    db.commit()

    return {"access_token": access_token, "token_type": "bearer"}

# ============================================================
# 👤 Récupération du profil (protégé)
# ============================================================
def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    """Décodage du JWT et récupération du profil utilisateur."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token invalide ou expiré.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: Optional[str] = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = get_user_by_email(db, email)
    if user is None:
        raise credentials_exception
    return user

@router.get("/me", response_model=UserOut)
def read_user_me(current_user: User = Depends(get_current_user)):
    """Retourne le profil complet de l’utilisateur connecté."""
    return current_user
