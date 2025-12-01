"""
Router gestion utilisateurs multi-sites
CRUD utilisateurs + permissions + accès magasins
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field

from backend.db import get_db
from backend.models.user import User
from backend.models.user_multisite import (
    UserStoreAccess, 
    PermissionType,
    has_permission,
    has_access_to_store,
    get_accessible_store_ids,
    ROLE_PERMISSIONS
)
from backend.middleware.auth import get_current_user, require_permission


router = APIRouter(prefix="/users", tags=["users"])


# ============================================
# SCHEMAS PYDANTIC
# ============================================

class UserStoreAccessCreate(BaseModel):
    """Création accès magasin"""
    store_id: int = Field(..., description="ID magasin")
    is_default: bool = Field(False, description="Magasin par défaut")


class UserStoreAccessResponse(BaseModel):
    """Réponse accès magasin"""
    id: int
    user_id: int
    store_id: int
    is_active: bool
    is_default: bool
    granted_at: datetime
    granted_by_user_id: Optional[int]
    
    class Config:
        from_attributes = True


class UserCreate(BaseModel):
    """Création utilisateur"""
    email: EmailStr = Field(..., description="Email unique")
    full_name: str = Field(..., min_length=2, max_length=255, description="Nom complet")
    phone: Optional[str] = Field(None, max_length=50, description="Téléphone")
    city: Optional[str] = Field(None, max_length=100, description="Ville")
    password: str = Field(..., min_length=8, description="Mot de passe")
    role: str = Field("user", description="Rôle: admin, manager, user")
    is_active: bool = Field(True, description="Compte actif")
    store_ids: List[int] = Field([], description="IDs magasins accessibles")
    default_store_id: Optional[int] = Field(None, description="Magasin par défaut")


class UserUpdate(BaseModel):
    """Mise à jour utilisateur"""
    full_name: Optional[str] = Field(None, min_length=2, max_length=255)
    phone: Optional[str] = Field(None, max_length=50)
    city: Optional[str] = Field(None, max_length=100)
    role: Optional[str] = None
    is_active: Optional[bool] = None
    password: Optional[str] = Field(None, min_length=8)


class UserResponse(BaseModel):
    """Réponse utilisateur"""
    id: int
    email: str
    full_name: Optional[str]
    phone: Optional[str]
    city: Optional[str]
    role: str
    is_active: bool
    is_superuser: bool
    last_login: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    permissions: List[str]
    accessible_store_ids: Optional[List[int]]
    
    class Config:
        from_attributes = True


class UserListResponse(BaseModel):
    """Liste paginée utilisateurs"""
    total: int
    users: List[UserResponse]


# ============================================
# HELPER : HASH PASSWORD
# ============================================

def hash_password(password: str) -> str:
    """Hash un mot de passe (simplifié pour démo)"""
    import hashlib
    return hashlib.sha256(password.encode()).hexdigest()


# Note: get_current_user et require_permission sont maintenant importés depuis backend.middleware.auth


# ============================================
# ENDPOINTS
# ============================================

@router.get("/me", response_model=UserResponse)
def get_current_user_info(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Informations utilisateur courant
    """
    # Permissions
    role_perms = ROLE_PERMISSIONS.get(current_user.role, [])
    permissions = [p.value for p in role_perms]
    
    if current_user.is_superuser:
        permissions = [p.value for p in PermissionType]
    
    # Magasins accessibles
    accessible_store_ids = get_accessible_store_ids(current_user, db)
    
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        phone=current_user.phone,
        city=current_user.city,
        role=current_user.role,
        is_active=current_user.is_active,
        is_superuser=current_user.is_superuser,
        last_login=current_user.last_login,
        created_at=current_user.created_at,
        updated_at=current_user.updated_at,
        permissions=permissions,
        accessible_store_ids=accessible_store_ids
    )


@router.get("", response_model=UserListResponse)
def list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    role: Optional[str] = Query(None, description="Filtrer par rôle"),
    is_active: Optional[bool] = Query(None, description="Filtrer par statut"),
    search: Optional[str] = Query(None, description="Recherche email/nom"),
    current_user: User = Depends(require_permission(PermissionType.VIEW_USERS)),
    db: Session = Depends(get_db)
):
    """
    Liste tous les utilisateurs (admin uniquement)
    
    Filtres :
    - role : admin, manager, user
    - is_active : true/false
    - search : recherche dans email et full_name
    """
    query = db.query(User)
    
    # Filtres
    if role:
        query = query.filter(User.role == role)
    
    if is_active is not None:
        query = query.filter(User.is_active == is_active)
    
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                User.email.like(search_term),
                User.full_name.like(search_term)
            )
        )
    
    # Total
    total = query.count()
    
    # Pagination
    users = query.order_by(User.created_at.desc()).offset(skip).limit(limit).all()
    
    # Construire réponses avec permissions et accès
    users_response = []
    for user in users:
        role_perms = ROLE_PERMISSIONS.get(user.role, [])
        permissions = [p.value for p in role_perms]
        if user.is_superuser:
            permissions = [p.value for p in PermissionType]
        
        accessible_store_ids = get_accessible_store_ids(user, db)
        
        users_response.append(UserResponse(
            id=user.id,
            email=user.email,
            full_name=user.full_name,
            phone=user.phone,
            city=user.city,
            role=user.role,
            is_active=user.is_active,
            is_superuser=user.is_superuser,
            last_login=user.last_login,
            created_at=user.created_at,
            updated_at=user.updated_at,
            permissions=permissions,
            accessible_store_ids=accessible_store_ids
        ))
    
    return UserListResponse(total=total, users=users_response)


@router.post("", response_model=UserResponse, status_code=201)
def create_user(
    user_data: UserCreate,
    current_user: User = Depends(require_permission(PermissionType.CREATE_USERS)),
    db: Session = Depends(get_db)
):
    """
    Créer un nouvel utilisateur
    
    Seuls les admins peuvent créer des utilisateurs.
    """
    # Vérifier email unique
    existing = db.query(User).filter(User.email == user_data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email déjà utilisé")
    
    # Créer utilisateur
    user = User(
        email=user_data.email,
        full_name=user_data.full_name,
        phone=user_data.phone,
        city=user_data.city,
        password_hash=hash_password(user_data.password),
        role=user_data.role,
        is_active=user_data.is_active,
        is_superuser=False
    )
    
    db.add(user)
    db.flush()
    
    # Créer accès magasins
    for store_id in user_data.store_ids:
        access = UserStoreAccess(
            user_id=user.id,
            store_id=store_id,
            is_default=(store_id == user_data.default_store_id),
            granted_by_user_id=current_user.id
        )
        db.add(access)
    
    db.commit()
    db.refresh(user)
    
    # Permissions
    role_perms = ROLE_PERMISSIONS.get(user.role, [])
    permissions = [p.value for p in role_perms]
    
    accessible_store_ids = get_accessible_store_ids(user, db)
    
    return UserResponse(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        phone=user.phone,
        city=user.city,
        role=user.role,
        is_active=user.is_active,
        is_superuser=user.is_superuser,
        last_login=user.last_login,
        created_at=user.created_at,
        updated_at=user.updated_at,
        permissions=permissions,
        accessible_store_ids=accessible_store_ids
    )


@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    current_user: User = Depends(require_permission(PermissionType.VIEW_USERS)),
    db: Session = Depends(get_db)
):
    """Détails d'un utilisateur"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    
    role_perms = ROLE_PERMISSIONS.get(user.role, [])
    permissions = [p.value for p in role_perms]
    if user.is_superuser:
        permissions = [p.value for p in PermissionType]
    
    accessible_store_ids = get_accessible_store_ids(user, db)
    
    return UserResponse(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        phone=user.phone,
        city=user.city,
        role=user.role,
        is_active=user.is_active,
        is_superuser=user.is_superuser,
        last_login=user.last_login,
        created_at=user.created_at,
        updated_at=user.updated_at,
        permissions=permissions,
        accessible_store_ids=accessible_store_ids
    )


@router.put("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    user_data: UserUpdate,
    current_user: User = Depends(require_permission(PermissionType.EDIT_USERS)),
    db: Session = Depends(get_db)
):
    """
    Mettre à jour un utilisateur
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    
    # Mettre à jour champs
    update_data = user_data.dict(exclude_unset=True)
    
    if "password" in update_data:
        update_data["password_hash"] = hash_password(update_data.pop("password"))
    
    for field, value in update_data.items():
        setattr(user, field, value)
    
    db.commit()
    db.refresh(user)
    
    # Permissions
    role_perms = ROLE_PERMISSIONS.get(user.role, [])
    permissions = [p.value for p in role_perms]
    if user.is_superuser:
        permissions = [p.value for p in PermissionType]
    
    accessible_store_ids = get_accessible_store_ids(user, db)
    
    return UserResponse(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        phone=user.phone,
        city=user.city,
        role=user.role,
        is_active=user.is_active,
        is_superuser=user.is_superuser,
        last_login=user.last_login,
        created_at=user.created_at,
        updated_at=user.updated_at,
        permissions=permissions,
        accessible_store_ids=accessible_store_ids
    )


@router.delete("/{user_id}", status_code=204)
def delete_user(
    user_id: int,
    current_user: User = Depends(require_permission(PermissionType.DELETE_USERS)),
    db: Session = Depends(get_db)
):
    """
    Supprimer un utilisateur (soft delete)
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    
    # Ne pas supprimer soi-même
    if user.id == current_user.id:
        raise HTTPException(status_code=400, detail="Impossible de se supprimer soi-même")
    
    # Soft delete
    user.is_active = False
    db.commit()
    
    return None


@router.get("/{user_id}/store-access", response_model=List[UserStoreAccessResponse])
def get_user_store_accesses(
    user_id: int,
    current_user: User = Depends(require_permission(PermissionType.VIEW_USERS)),
    db: Session = Depends(get_db)
):
    """
    Liste des accès magasins d'un utilisateur
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    
    accesses = db.query(UserStoreAccess).filter(
        UserStoreAccess.user_id == user_id
    ).order_by(UserStoreAccess.is_default.desc(), UserStoreAccess.store_id).all()
    
    return accesses


@router.post("/{user_id}/store-access", response_model=UserStoreAccessResponse, status_code=201)
def grant_store_access(
    user_id: int,
    access_data: UserStoreAccessCreate,
    current_user: User = Depends(require_permission(PermissionType.EDIT_USERS)),
    db: Session = Depends(get_db)
):
    """
    Donner accès à un magasin
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    
    # Vérifier si accès existe déjà
    existing = db.query(UserStoreAccess).filter(
        and_(
            UserStoreAccess.user_id == user_id,
            UserStoreAccess.store_id == access_data.store_id
        )
    ).first()
    
    if existing:
        if existing.is_active:
            raise HTTPException(status_code=400, detail="Accès déjà accordé")
        # Réactiver
        existing.grant()
        if access_data.is_default:
            existing.is_default = True
        db.commit()
        db.refresh(existing)
        return existing
    
    # Créer nouvel accès
    access = UserStoreAccess(
        user_id=user_id,
        store_id=access_data.store_id,
        is_default=access_data.is_default,
        granted_by_user_id=current_user.id
    )
    db.add(access)
    db.commit()
    db.refresh(access)
    
    return access


@router.delete("/{user_id}/store-access/{store_id}", status_code=204)
def revoke_store_access(
    user_id: int,
    store_id: int,
    current_user: User = Depends(require_permission(PermissionType.EDIT_USERS)),
    db: Session = Depends(get_db)
):
    """
    Révoquer accès à un magasin
    """
    access = db.query(UserStoreAccess).filter(
        and_(
            UserStoreAccess.user_id == user_id,
            UserStoreAccess.store_id == store_id,
            UserStoreAccess.is_active == True
        )
    ).first()
    
    if not access:
        raise HTTPException(status_code=404, detail="Accès non trouvé")
    
    access.revoke(current_user.id)
    db.commit()
    
    return None


@router.get("/permissions/list", response_model=dict)
def list_all_permissions(
    current_user: User = Depends(get_current_user)
):
    """
    Liste toutes les permissions disponibles par catégorie
    """
    permissions_by_category = {}
    
    for perm in PermissionType:
        # Extraire catégorie du nom (avant le premier _)
        parts = perm.value.split('_')
        category = parts[0].lower()
        
        if category not in permissions_by_category:
            permissions_by_category[category] = []
        
        permissions_by_category[category].append({
            "code": perm.value,
            "name": perm.value.replace('_', ' ').title()
        })
    
    return permissions_by_category


@router.get("/roles/permissions", response_model=dict)
def get_role_permissions(
    current_user: User = Depends(get_current_user)
):
    """
    Retourne les permissions par rôle
    """
    return {
        role: [p.value for p in perms]
        for role, perms in ROLE_PERMISSIONS.items()
    }
