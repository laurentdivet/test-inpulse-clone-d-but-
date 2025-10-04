"""
Core Security utilities
Gère le hachage des mots de passe et la création / vérification de tokens JWT.
Utilisé dans les routes d’authentification et pour sécuriser les endpoints protégés.
"""

from datetime import datetime, timedelta
from jose import jwt, JWTError
from passlib.context import CryptContext
from typing import Optional
from core.config import settings  # ⚙️ fichier config centralisé

# === Contexte de chiffrement bcrypt ===
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ===============================
# 🔐 Gestion des mots de passe
# ===============================
def get_password_hash(password: str) -> str:
    """Retourne le hash bcrypt d’un mot de passe en clair."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Vérifie si un mot de passe correspond à son hash."""
    return pwd_context.verify(plain_password, hashed_password)


# ===============================
# 🔑 Gestion du JWT
# ===============================
def create_access_token(subject: str, expires_delta: Optional[timedelta] = None) -> str:
    """Crée un token JWT signé pour un utilisateur donné (subject = user_id)."""
    if expires_delta is None:
        expires_delta = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    expire = datetime.utcnow() + expires_delta
    to_encode = {"sub": str(subject), "exp": expire}

    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )

    return encoded_jwt


def decode_token(token: str) -> Optional[str]:
    """Décode un JWT et retourne le champ 'sub' (user_id)."""
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        return payload.get("sub")
    except JWTError:
        return None
