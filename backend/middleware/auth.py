"""
Middleware d'authentification JWT
Gestion tokens, vérification permissions, rate limiting
"""
from datetime import datetime, timedelta
from typing import Optional, List
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from sqlalchemy.orm import Session
from pydantic import BaseModel
import time
from collections import defaultdict

from backend.db import get_db
from backend.models.user import User
from backend.models.user_multisite import (
    PermissionType,
    has_permission,
    has_access_to_store,
    get_accessible_store_ids
)


# ============================================
# CONFIGURATION JWT
# ============================================

import os
from dotenv import load_dotenv

# Charger variables d'environnement
load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY", "fallback-secret-key-change-me")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
REFRESH_TOKEN_EXPIRE_DAYS = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))


# ============================================
# SCHEMAS
# ============================================

class TokenData(BaseModel):
    """Données contenues dans le token JWT"""
    user_id: int
    email: str
    role: str
    exp: datetime


class TokenResponse(BaseModel):
    """Réponse token d'authentification"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int = ACCESS_TOKEN_EXPIRE_MINUTES * 60


# ============================================
# RATE LIMITING (Simple In-Memory)
# ============================================

class RateLimiter:
    """
    Rate limiter simple en mémoire
    En production, utiliser Redis
    """
    def __init__(self):
        self.requests = defaultdict(list)
        self.max_requests = 100  # Max requêtes
        self.window = 60  # Par minute
    
    def is_allowed(self, identifier: str) -> bool:
        """Vérifie si la requête est autorisée"""
        now = time.time()
        
        # Nettoyer anciennes requêtes
        self.requests[identifier] = [
            req_time for req_time in self.requests[identifier]
            if now - req_time < self.window
        ]
        
        # Vérifier limite
        if len(self.requests[identifier]) >= self.max_requests:
            return False
        
        # Ajouter requête
        self.requests[identifier].append(now)
        return True


rate_limiter = RateLimiter()


# ============================================
# JWT HELPERS
# ============================================

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Créer un token JWT d'accès
    
    Args:
        data: Données à encoder (user_id, email, role)
        expires_delta: Durée de validité
    
    Returns:
        str: Token JWT encodé
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def create_refresh_token(data: dict) -> str:
    """
    Créer un token JWT de refresh
    
    Args:
        data: Données à encoder (user_id, email)
    
    Returns:
        str: Refresh token JWT encodé
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def decode_token(token: str) -> TokenData:
    """
    Décoder et valider un token JWT
    
    Args:
        token: Token JWT à décoder
    
    Returns:
        TokenData: Données extraites du token
    
    Raises:
        HTTPException: Si token invalide ou expiré
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = payload.get("user_id")
        email: str = payload.get("email")
        role: str = payload.get("role")
        exp: int = payload.get("exp")
        
        if user_id is None or email is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token invalide",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        return TokenData(
            user_id=user_id,
            email=email,
            role=role,
            exp=datetime.fromtimestamp(exp)
        )
    
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token invalide ou expiré",
            headers={"WWW-Authenticate": "Bearer"},
        )


# ============================================
# SECURITY SCHEME
# ============================================

security = HTTPBearer()


# ============================================
# DEPENDENCIES
# ============================================

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """
    Récupérer l'utilisateur courant depuis le token JWT
    
    Args:
        credentials: Credentials Bearer token
        db: Session database
    
    Returns:
        User: Utilisateur authentifié
    
    Raises:
        HTTPException: Si authentification échoue
    """
    token = credentials.credentials
    token_data = decode_token(token)
    
    # Récupérer utilisateur en base
    user = db.query(User).filter(User.id == token_data.user_id).first()
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Utilisateur non trouvé",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Compte désactivé"
        )
    
    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """Alias pour get_current_user avec vérification active"""
    return current_user


def require_permission(permission: PermissionType):
    """
    Décorateur de dépendance pour vérifier une permission
    
    Usage:
        @router.get("/protected")
        def protected_route(
            user: User = Depends(require_permission(PermissionType.VIEW_DASHBOARD))
        ):
            ...
    """
    async def permission_checker(
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
    ) -> User:
        if not has_permission(current_user, permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission requise: {permission.value}"
            )
        return current_user
    
    return permission_checker


def require_role(*allowed_roles: str):
    """
    Décorateur de dépendance pour vérifier le rôle
    
    Usage:
        @router.get("/admin-only")
        def admin_route(
            user: User = Depends(require_role("admin"))
        ):
            ...
    """
    async def role_checker(
        current_user: User = Depends(get_current_user)
    ) -> User:
        if current_user.role not in allowed_roles and not current_user.is_superuser:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Rôle requis: {', '.join(allowed_roles)}"
            )
        return current_user
    
    return role_checker


def require_store_access(store_id_param: str = "store_id"):
    """
    Décorateur de dépendance pour vérifier l'accès à un magasin
    
    Args:
        store_id_param: Nom du paramètre contenant le store_id
    
    Usage:
        @router.get("/stores/{store_id}/data")
        def store_data(
            store_id: int,
            user: User = Depends(require_store_access())
        ):
            ...
    """
    async def store_access_checker(
        request: Request,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
    ) -> User:
        # Extraire store_id depuis path params ou query params
        store_id = request.path_params.get(store_id_param) or request.query_params.get(store_id_param)
        
        if store_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Paramètre {store_id_param} requis"
            )
        
        try:
            store_id = int(store_id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Paramètre {store_id_param} doit être un entier"
            )
        
        if not has_access_to_store(current_user, store_id, db):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Accès refusé au magasin {store_id}"
            )
        
        return current_user
    
    return store_access_checker


async def check_rate_limit(request: Request):
    """
    Middleware de rate limiting
    
    Limite le nombre de requêtes par IP
    """
    client_ip = request.client.host
    
    if not rate_limiter.is_allowed(client_ip):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Trop de requêtes. Veuillez réessayer plus tard."
        )


# ============================================
# FILTRAGE MAGASINS
# ============================================

def filter_stores_by_access(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Optional[List[int]]:
    """
    Retourne la liste des store_ids accessibles par l'utilisateur
    À utiliser dans les requêtes pour filtrer les données
    
    Returns:
        None si accès à tous les magasins, sinon List[int]
    
    Usage:
        @router.get("/data")
        def get_data(
            store_ids: Optional[List[int]] = Depends(filter_stores_by_access),
            db: Session = Depends(get_db)
        ):
            query = db.query(Data)
            if store_ids is not None:
                query = query.filter(Data.store_id.in_(store_ids))
            return query.all()
    """
    return get_accessible_store_ids(current_user, db)


# ============================================
# HELPERS AUTHENTIFICATION
# ============================================

def generate_tokens(user: User) -> TokenResponse:
    """
    Générer les tokens d'authentification pour un utilisateur
    
    Args:
        user: Instance User
    
    Returns:
        TokenResponse: Access token + Refresh token
    """
    access_token = create_access_token(
        data={
            "user_id": user.id,
            "email": user.email,
            "role": user.role
        }
    )
    
    refresh_token = create_refresh_token(
        data={
            "user_id": user.id,
            "email": user.email
        }
    )
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Vérifier un mot de passe
    
    TODO: Utiliser passlib avec bcrypt en production
    """
    import hashlib
    return hashlib.sha256(plain_password.encode()).hexdigest() == hashed_password


# ============================================
# EXEMPLES D'UTILISATION
# ============================================

"""
# 1. Route protégée simple
@router.get("/protected")
async def protected_route(
    current_user: User = Depends(get_current_user)
):
    return {"message": f"Hello {current_user.full_name}"}


# 2. Route avec permission spécifique
@router.get("/inventory")
async def get_inventory(
    current_user: User = Depends(require_permission(PermissionType.VIEW_INVENTORY))
):
    return {"inventory": [...]}


# 3. Route réservée aux admins
@router.post("/users")
async def create_user(
    user_data: UserCreate,
    current_user: User = Depends(require_role("admin"))
):
    return {"created": True}


# 4. Route avec accès magasin
@router.get("/stores/{store_id}/sales")
async def get_store_sales(
    store_id: int,
    current_user: User = Depends(require_store_access()),
    db: Session = Depends(get_db)
):
    return {"sales": [...]}


# 5. Route avec filtrage automatique par magasins
@router.get("/dashboard")
async def get_dashboard(
    store_ids: Optional[List[int]] = Depends(filter_stores_by_access),
    db: Session = Depends(get_db)
):
    query = db.query(Sales)
    if store_ids is not None:
        query = query.filter(Sales.store_id.in_(store_ids))
    return query.all()


# 6. Route avec rate limiting
@router.post("/expensive-operation", dependencies=[Depends(check_rate_limit)])
async def expensive_operation():
    return {"result": "..."}
"""
