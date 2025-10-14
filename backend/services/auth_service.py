"""
Service d'authentification utilisateur (Inpulse-AI Clone)
- Hash et vérification de mot de passe
- Génération et décodage de token JWT
"""

import os
import bcrypt
import jwt
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from db import SessionLocal
from backend.models.user import User

# --- Clé secrète JWT ---
SECRET_KEY = os.getenv("JWT_SECRET", "super_secret_key_change_me")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24h


# ===============================
# 🔐 Fonctions utilitaires
# ===============================

def hash_password(password: str) -> str:
    """Hash un mot de passe en utilisant bcrypt."""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")


def verify_password(password: str, hashed: str) -> bool:
    """Vérifie qu’un mot de passe correspond à son hash."""
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


def create_access_token(data: dict, expires_delta: timedelta = None):
    """Crée un token JWT avec une expiration."""
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def decode_access_token(token: str):
    """Décode un token JWT et retourne le payload."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


# ===============================
# 👤 Services utilisateur
# ===============================

def create_user(email: str, password: str, role: str = "user"):
    """Crée un utilisateur avec hash de mot de passe."""
    with SessionLocal() as db:
        existing = db.query(User).filter(User.email == email).first()
        if existing:
            raise ValueError("Utilisateur déjà existant")

        hashed_pw = hash_password(password)
        user = User(email=email, password_hash=hashed_pw, role=role)
        db.add(user)
        db.commit()
        db.refresh(user)
        return user


def authenticate_user(db: Session, email: str, password: str):
    """Vérifie les identifiants utilisateur."""
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(password, user.password_hash):
        return None
    return user


def get_current_user(token: str, db: Session = None):
    """Récupère l'utilisateur depuis le token JWT."""
    payload = decode_access_token(token)
    if not payload or "sub" not in payload:
        return None

    user_id = payload["sub"]
    db = db or SessionLocal()
    return db.query(User).filter(User.id == user_id).first()
