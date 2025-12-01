"""
Router d'authentification
Login, logout, refresh token, changement mot de passe
"""
from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional

from backend.db import get_db
from backend.models.user import User
from backend.middleware.auth import (
    generate_tokens,
    verify_password,
    TokenResponse,
    get_current_user,
    decode_token,
    create_access_token
)
import hashlib


router = APIRouter(prefix="/auth", tags=["auth"])


# ============================================
# SCHEMAS
# ============================================

class LoginRequest(BaseModel):
    """Requête de connexion"""
    email: EmailStr = Field(..., description="Email utilisateur")
    password: str = Field(..., min_length=8, description="Mot de passe")


class RefreshRequest(BaseModel):
    """Requête de refresh token"""
    refresh_token: str = Field(..., description="Refresh token")


class ChangePasswordRequest(BaseModel):
    """Requête de changement de mot de passe"""
    old_password: str = Field(..., min_length=8, description="Ancien mot de passe")
    new_password: str = Field(..., min_length=8, description="Nouveau mot de passe")


class UserProfileResponse(BaseModel):
    """Réponse profil utilisateur"""
    id: int
    email: str
    full_name: Optional[str]
    role: str
    is_active: bool
    is_superuser: bool
    last_login: Optional[datetime]
    
    class Config:
        from_attributes = True


# ============================================
# ENDPOINTS
# ============================================

@router.post("/login", response_model=TokenResponse)
async def login(
    login_data: LoginRequest,
    response: Response,
    db: Session = Depends(get_db)
):
    """
    Connexion utilisateur
    
    Retourne un access token et un refresh token.
    
    **Paramètres** :
    - email : Email utilisateur
    - password : Mot de passe
    
    **Réponse** :
    - access_token : Token JWT d'accès (60 min)
    - refresh_token : Token JWT de refresh (7 jours)
    - token_type : "bearer"
    - expires_in : Durée validité en secondes
    
    **Exemple** :
    ```bash
    curl -X POST http://localhost:8001/api/auth/login \
      -H "Content-Type: application/json" \
      -d '{
        "email": "admin@delicego.fr",
        "password": "SecurePass123!"
      }'
    ```
    """
    # Chercher utilisateur par email
    user = db.query(User).filter(User.email == login_data.email).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe incorrect"
        )
    
    # Vérifier mot de passe
    if not verify_password(login_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe incorrect"
        )
    
    # Vérifier compte actif
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Compte désactivé"
        )
    
    # Mettre à jour last_login
    user.last_login = datetime.utcnow()
    db.commit()
    
    # Générer tokens
    tokens = generate_tokens(user)
    
    # Optionnel : Définir cookie HTTP-only pour le refresh token
    response.set_cookie(
        key="refresh_token",
        value=tokens.refresh_token,
        httponly=True,
        max_age=7 * 24 * 60 * 60,  # 7 jours
        secure=False,  # True en production avec HTTPS
        samesite="lax"
    )
    
    return tokens


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    refresh_data: RefreshRequest,
    db: Session = Depends(get_db)
):
    """
    Rafraîchir le token d'accès
    
    Utilise le refresh token pour obtenir un nouveau access token.
    
    **Paramètres** :
    - refresh_token : Token de refresh obtenu lors du login
    
    **Réponse** :
    - Nouveaux access_token et refresh_token
    
    **Exemple** :
    ```bash
    curl -X POST http://localhost:8001/api/auth/refresh \
      -H "Content-Type: application/json" \
      -d '{
        "refresh_token": "eyJhbGc..."
      }'
    ```
    """
    try:
        # Décoder refresh token
        token_data = decode_token(refresh_data.refresh_token)
        
        # Vérifier type token
        payload = decode_token(refresh_data.refresh_token)
        
        # Récupérer utilisateur
        user = db.query(User).filter(User.id == token_data.user_id).first()
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Utilisateur non trouvé"
            )
        
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Compte désactivé"
            )
        
        # Générer nouveaux tokens
        return generate_tokens(user)
    
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token de refresh invalide"
        )


@router.post("/logout", status_code=204)
async def logout(
    response: Response,
    current_user: User = Depends(get_current_user)
):
    """
    Déconnexion utilisateur
    
    Supprime le cookie de refresh token.
    
    Note: Côté client, supprimez également l'access token du localStorage.
    
    **Authentification requise** : Bearer token
    
    **Exemple** :
    ```bash
    curl -X POST http://localhost:8001/api/auth/logout \
      -H "Authorization: Bearer eyJhbGc..."
    ```
    """
    # Supprimer cookie refresh token
    response.delete_cookie(key="refresh_token")
    
    # Note: En production, ajouter le token à une blacklist Redis
    # jusqu'à son expiration naturelle
    
    return None


@router.get("/me", response_model=UserProfileResponse)
async def get_profile(
    current_user: User = Depends(get_current_user)
):
    """
    Profil utilisateur courant
    
    Retourne les informations de l'utilisateur authentifié.
    
    **Authentification requise** : Bearer token
    
    **Exemple** :
    ```bash
    curl -X GET http://localhost:8001/api/auth/me \
      -H "Authorization: Bearer eyJhbGc..."
    ```
    """
    return UserProfileResponse(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        role=current_user.role,
        is_active=current_user.is_active,
        is_superuser=current_user.is_superuser,
        last_login=current_user.last_login
    )


@router.post("/change-password", status_code=204)
async def change_password(
    password_data: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Changer le mot de passe
    
    **Authentification requise** : Bearer token
    
    **Paramètres** :
    - old_password : Mot de passe actuel
    - new_password : Nouveau mot de passe (min 8 caractères)
    
    **Exemple** :
    ```bash
    curl -X POST http://localhost:8001/api/auth/change-password \
      -H "Authorization: Bearer eyJhbGc..." \
      -H "Content-Type: application/json" \
      -d '{
        "old_password": "OldPass123!",
        "new_password": "NewPass456!"
      }'
    ```
    """
    # Vérifier ancien mot de passe
    if not verify_password(password_data.old_password, current_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mot de passe actuel incorrect"
        )
    
    # Vérifier que nouveau ≠ ancien
    if password_data.old_password == password_data.new_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Le nouveau mot de passe doit être différent"
        )
    
    # Hash nouveau mot de passe
    new_hash = hashlib.sha256(password_data.new_password.encode()).hexdigest()
    
    # Mettre à jour
    current_user.password_hash = new_hash
    db.commit()
    
    return None


@router.post("/verify-token")
async def verify_token(
    current_user: User = Depends(get_current_user)
):
    """
    Vérifier la validité d'un token
    
    Endpoint utile pour valider côté client si le token est toujours valide.
    
    **Authentification requise** : Bearer token
    
    **Réponse** :
    - valid : true
    - user_id : ID utilisateur
    - email : Email utilisateur
    
    **Exemple** :
    ```bash
    curl -X POST http://localhost:8001/api/auth/verify-token \
      -H "Authorization: Bearer eyJhbGc..."
    ```
    """
    return {
        "valid": True,
        "user_id": current_user.id,
        "email": current_user.email,
        "role": current_user.role
    }


# ============================================
# ENDPOINT RESET PASSWORD (Optionnel)
# ============================================

@router.post("/forgot-password")
async def forgot_password(
    email: EmailStr,
    db: Session = Depends(get_db)
):
    """
    Demande de réinitialisation mot de passe
    
    TODO: Implémenter envoi email avec lien de reset
    
    **Paramètres** :
    - email : Email utilisateur
    
    **Note** : Pour des raisons de sécurité, renvoie toujours 200
    même si l'email n'existe pas.
    """
    user = db.query(User).filter(User.email == email).first()
    
    if user:
        # TODO: Générer token reset password
        # TODO: Envoyer email avec lien
        pass
    
    # Toujours renvoyer succès (pour ne pas révéler si email existe)
    return {
        "message": "Si l'email existe, un lien de réinitialisation a été envoyé"
    }


@router.post("/reset-password/{reset_token}")
async def reset_password(
    reset_token: str,
    new_password: str = Field(..., min_length=8),
    db: Session = Depends(get_db)
):
    """
    Réinitialiser le mot de passe avec un token
    
    TODO: Implémenter validation token reset
    
    **Paramètres** :
    - reset_token : Token reçu par email
    - new_password : Nouveau mot de passe
    """
    # TODO: Valider reset_token
    # TODO: Récupérer utilisateur
    # TODO: Mettre à jour mot de passe
    
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Fonctionnalité non encore implémentée"
    )
