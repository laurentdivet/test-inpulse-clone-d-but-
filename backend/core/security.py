#!/usr/bin/env python3
"""
Core Security Utilities
-----------------------------------------------------
Gère :
- Le hachage des mots de passe (bcrypt)
- La génération et la vérification de tokens JWT
- La validation d’authentification utilisateur pour FastAPI

Utilisé dans :
- routes d’authentification (`auth.py`)
- dépendances FastAPI (`get_current_user`)
"""

from datetime import datetime, timedelta
from typing import Optional

from jose import jwt, JWTError
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from core.config import settings  # ⚙️ Configuration centralisée (.env -> BaseSettings)

# ============================================================
# 🔐 Configuration globale
# ============================================================

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ✅ Chemin correct pour Swagger UI et dépendances OAuth2
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


# ============================================================
# 🧂 Hachage & Vérification de mots de passe
# ============================================================

def get_password_hash(password: str) -> str:
    """Retourne le hash bcrypt d’un mot de passe en clair."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Vérifie si un mot de passe en clair correspond à son hash."""
    return pwd_context.verify(plain_password, hashed_password)


# ============================================================
# 🎫 Gestion des Tokens JWT
# ============================================================

def create_access_token(subject: str, expires_delta: Optional[timedelta] = None) -> str:
    """
    Crée un token JWT signé pour un utilisateur donné.
    :param subject: identifiant ou email de l’utilisateur
    :param expires_delta: durée de validité du token
    :return: jeton JWT encodé
    """
    if expires_delta is None:
        expires_delta = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    expire = datetime.utcnow() + expires_delta
    payload = {
        "sub": str(subject),
        "exp": expire,
        "iat": datetime.utcnow(),  # date d’émission
    }

    encoded_jwt = jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )
    return encoded_jwt


def decode_token(token: str) -> Optional[str]:
    """
    Décode un JWT et retourne le champ `sub` (identifiant utilisateur).
    Retourne None si le token est invalide ou expiré.
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )
        return payload.get("sub")
    except JWTError as e:
        print(f"⚠️ Erreur JWT : {e}")
        return None


# ============================================================
# 👤 FastAPI - dépendance de sécurité
# ============================================================

def get_current_user(token: str = Depends(oauth2_scheme)) -> str:
    """
    Dépendance FastAPI : récupère l'utilisateur courant à partir du token JWT.
    Lève une exception HTTP 401 si invalide.
    """
    user_id = decode_token(token)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token invalide ou expiré. Veuillez vous reconnecter.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user_id


# ============================================================
# 🧪 Exécution locale de test
# ============================================================

if __name__ == "__main__":
    print("=== 🔐 TEST LOCAL SECURITY MODULE ===")
    pwd = "demo123"
    hashed = get_password_hash(pwd)
    print(f"Hash : {hashed}")
    print("Vérification OK :", verify_password(pwd, hashed))

    token = create_access_token("user@example.com")
    print(f"\n🎫 Token généré :\n{token}")
    print(f"📦 Décodé : {decode_token(token)}")
