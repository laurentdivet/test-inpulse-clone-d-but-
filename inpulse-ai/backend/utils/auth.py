from datetime import datetime, timedelta
from jose import jwt
from passlib.context import CryptContext
from core.settings import settings

# On passe de bcrypt → bcrypt_sha256
pwd_context = CryptContext(schemes=["bcrypt_sha256"], deprecated="auto")

def hash_password(password: str) -> str:
    """Hash avec bcrypt_sha256 (préhachage SHA256 intégré)."""
    return pwd_context.hash(password)

def verify_password(password: str, hashed: str) -> bool:
    """Vérifie le mot de passe avec bcrypt_sha256."""
    return pwd_context.verify(password, hashed)

def create_access_token(sub: str, role: str):
    exp = datetime.utcnow() + timedelta(minutes=settings.TOKEN_TTL_MIN)
    payload = {"sub": sub, "role": role, "exp": exp}
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALG)
