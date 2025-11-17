# =============================================================
# 👤 Route /api/user/me – Délice’Go Authenticated Profile API
# -------------------------------------------------------------
# ✅ Récupère le profil utilisateur à partir du token JWT
# ✅ Protégée via dépendance get_current_user()
# ✅ Compatible avec le frontend React (Account.jsx)
# =============================================================

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.user import User
from backend.services.auth import get_current_user
from backend.schemas.user import UserOut

router = APIRouter(prefix="/api/user", tags=["User"])

@router.get("/me", response_model=UserOut)
def read_user_me(current_user: User = Depends(get_current_user)):
    """
    Retourne le profil de l’utilisateur actuellement connecté.
    """
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Utilisateur non authentifié.",
        )
    return current_user
