# =============================================================
# 👤 User Schemas – Délice’Go (FastAPI + Pydantic v2)
# -------------------------------------------------------------
# ✅ Modèles cohérents entre création, lecture et token JWT
# ✅ Compatible avec ORM (SQLAlchemy)
# ✅ Utilisé dans les routes /auth et /user/me
# =============================================================

from pydantic import BaseModel, EmailStr
from typing import Optional

# ============================================================
# 🔹 Base commune
# ============================================================
class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None
    city: Optional[str] = None
    phone: Optional[str] = None


# ============================================================
# 🔹 Création utilisateur (inscription)
# ============================================================
class UserCreate(UserBase):
    password: str


# ============================================================
# 🔹 Sortie utilisateur (profil ou admin)
# ============================================================
class UserOut(UserBase):
    id: int
    is_active: bool
    is_superuser: bool

    class Config:
        from_attributes = True  # ✅ compatible avec SQLAlchemy ORM


# ============================================================
# 🔹 Token JWT
# ============================================================
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ============================================================
# 🔹 Réponse complète après login (token + user)
# ============================================================
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Optional[UserOut] = None
