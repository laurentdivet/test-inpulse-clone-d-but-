"""
Extension multi-sites pour le système utilisateurs
Ajoute les rôles granulaires, permissions et accès par magasin
"""
from datetime import datetime
from typing import List, Optional
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Table, Enum as SQLEnum, Text
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import relationship
import enum
from backend.core.database import Base


# ============================================
# ENUMS
# ============================================

class PermissionType(str, enum.Enum):
    """Types de permissions granulaires"""
    # Dashboard
    VIEW_DASHBOARD = "VIEW_DASHBOARD"
    VIEW_ALL_STORES = "VIEW_ALL_STORES"
    
    # Stocks
    VIEW_INVENTORY = "VIEW_INVENTORY"
    EDIT_INVENTORY = "EDIT_INVENTORY"
    PHYSICAL_COUNT = "PHYSICAL_COUNT"
    EXPORT_INVENTORY = "EXPORT_INVENTORY"
    
    # Achats
    VIEW_PURCHASES = "VIEW_PURCHASES"
    CREATE_PURCHASE = "CREATE_PURCHASE"
    EDIT_PURCHASE = "EDIT_PURCHASE"
    DELETE_PURCHASE = "DELETE_PURCHASE"
    SEND_PURCHASE = "SEND_PURCHASE"
    RECEIVE_PURCHASE = "RECEIVE_PURCHASE"
    
    # Fournisseurs
    VIEW_SUPPLIERS = "VIEW_SUPPLIERS"
    EDIT_SUPPLIERS = "EDIT_SUPPLIERS"
    
    # Notifications
    VIEW_NOTIFICATIONS = "VIEW_NOTIFICATIONS"
    CREATE_NOTIFICATIONS = "CREATE_NOTIFICATIONS"
    
    # Rapports
    VIEW_REPORTS = "VIEW_REPORTS"
    VIEW_ANALYTICS = "VIEW_ANALYTICS"
    EXPORT_REPORTS = "EXPORT_REPORTS"
    
    # Utilisateurs
    VIEW_USERS = "VIEW_USERS"
    CREATE_USERS = "CREATE_USERS"
    EDIT_USERS = "EDIT_USERS"
    DELETE_USERS = "DELETE_USERS"
    ASSIGN_ROLES = "ASSIGN_ROLES"
    
    # Système
    VIEW_LOGS = "VIEW_LOGS"
    MANAGE_SETTINGS = "MANAGE_SETTINGS"


# ============================================
# TABLES ASSOCIATION
# ============================================

# Association User <-> Permission (Many-to-Many)
user_permissions = Table(
    'user_permissions',
    Base.metadata,
    Column('user_id', mysql.BIGINT(unsigned=True), ForeignKey('users.id', ondelete='CASCADE'), primary_key=True),
    Column('permission_type', SQLEnum(PermissionType), primary_key=True),
    Column('created_at', DateTime, default=datetime.utcnow)
)


# ============================================
# MODÈLES
# ============================================

class UserStoreAccess(Base):
    """
    Accès utilisateur à un magasin spécifique
    Permet de limiter l'accès par magasin pour les rôles non-admin
    """
    __tablename__ = "user_store_access"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(mysql.BIGINT(unsigned=True), ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    store_id = Column(mysql.BIGINT(unsigned=True), ForeignKey('stores.id', ondelete='CASCADE'), nullable=False, index=True)
    
    is_active = Column(Boolean, default=True, nullable=False, comment="Accès actif")
    is_default = Column(Boolean, default=False, nullable=False, comment="Magasin par défaut")
    
    granted_at = Column(DateTime, default=datetime.utcnow, comment="Date octroi accès")
    granted_by_user_id = Column(mysql.BIGINT(unsigned=True), ForeignKey('users.id'), nullable=True, comment="Octroyé par")
    
    revoked_at = Column(DateTime, nullable=True, comment="Date révocation")
    revoked_by_user_id = Column(mysql.BIGINT(unsigned=True), ForeignKey('users.id'), nullable=True, comment="Révoqué par")
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relations
    user = relationship("User", foreign_keys=[user_id], backref="store_accesses")
    granted_by = relationship("User", foreign_keys=[granted_by_user_id])
    revoked_by = relationship("User", foreign_keys=[revoked_by_user_id])
    
    def __repr__(self):
        return f"<UserStoreAccess user_id={self.user_id} store_id={self.store_id} active={self.is_active}>"
    
    def revoke(self, revoked_by_user_id: int):
        """Révoquer l'accès"""
        self.is_active = False
        self.revoked_at = datetime.utcnow()
        self.revoked_by_user_id = revoked_by_user_id
    
    def grant(self):
        """Accorder l'accès"""
        self.is_active = True
        self.revoked_at = None
        self.revoked_by_user_id = None


# ============================================
# PERMISSIONS PAR RÔLE (CONFIG)
# ============================================

ROLE_PERMISSIONS = {
    "admin": [
        # Admin a TOUTES les permissions
        p for p in PermissionType
    ],
    
    "manager": [
        PermissionType.VIEW_DASHBOARD,
        PermissionType.VIEW_INVENTORY,
        PermissionType.EDIT_INVENTORY,
        PermissionType.PHYSICAL_COUNT,
        PermissionType.EXPORT_INVENTORY,
        PermissionType.VIEW_PURCHASES,
        PermissionType.CREATE_PURCHASE,
        PermissionType.EDIT_PURCHASE,
        PermissionType.SEND_PURCHASE,
        PermissionType.RECEIVE_PURCHASE,
        PermissionType.VIEW_SUPPLIERS,
        PermissionType.VIEW_NOTIFICATIONS,
        PermissionType.CREATE_NOTIFICATIONS,
        PermissionType.VIEW_REPORTS,
        PermissionType.VIEW_ANALYTICS,
        PermissionType.EXPORT_REPORTS,
    ],
    
    "user": [
        PermissionType.VIEW_DASHBOARD,
        PermissionType.VIEW_INVENTORY,
        PermissionType.PHYSICAL_COUNT,
        PermissionType.VIEW_PURCHASES,
        PermissionType.VIEW_NOTIFICATIONS,
        PermissionType.VIEW_REPORTS,
    ],
}


# ============================================
# FONCTIONS HELPER
# ============================================

def has_permission(user, permission: PermissionType) -> bool:
    """
    Vérifie si l'utilisateur possède une permission
    
    Args:
        user: Instance User
        permission: Type de permission à vérifier
    
    Returns:
        bool: True si l'utilisateur a la permission
    """
    if not user.is_active:
        return False
    
    # Superuser a toutes les permissions
    if user.is_superuser:
        return True
    
    # Vérifier via le rôle
    role_perms = ROLE_PERMISSIONS.get(user.role, [])
    return permission in role_perms


def has_access_to_store(user, store_id: int, db) -> bool:
    """
    Vérifie si l'utilisateur a accès à un magasin
    
    Args:
        user: Instance User
        store_id: ID du magasin
        db: Session database
    
    Returns:
        bool: True si l'utilisateur a accès
    """
    if not user.is_active:
        return False
    
    # Admin et superuser ont accès à tout
    if user.is_superuser or user.role == "admin":
        return True
    
    # Manager avec VIEW_ALL_STORES
    if user.role == "manager" and has_permission(user, PermissionType.VIEW_ALL_STORES):
        return True
    
    # Vérifier accès spécifique
    access = db.query(UserStoreAccess).filter(
        UserStoreAccess.user_id == user.id,
        UserStoreAccess.store_id == store_id,
        UserStoreAccess.is_active == True
    ).first()
    
    return access is not None


def get_accessible_store_ids(user, db) -> Optional[List[int]]:
    """
    Retourne la liste des IDs magasins accessibles
    
    Args:
        user: Instance User
        db: Session database
    
    Returns:
        None si accès à tous, sinon List[int] des store_ids
    """
    if not user.is_active:
        return []
    
    # Admin/superuser = tous les magasins
    if user.is_superuser or user.role == "admin":
        return None  # None = tous
    
    # Manager avec VIEW_ALL_STORES
    if user.role == "manager" and has_permission(user, PermissionType.VIEW_ALL_STORES):
        return None
    
    # Liste spécifique
    accesses = db.query(UserStoreAccess).filter(
        UserStoreAccess.user_id == user.id,
        UserStoreAccess.is_active == True
    ).all()
    
    return [access.store_id for access in accesses]


def get_default_store_id(user, db) -> Optional[int]:
    """
    Retourne le magasin par défaut de l'utilisateur
    
    Args:
        user: Instance User
        db: Session database
    
    Returns:
        int: ID du magasin par défaut, ou None
    """
    if not user.is_active:
        return None
    
    # Chercher magasin par défaut
    access = db.query(UserStoreAccess).filter(
        UserStoreAccess.user_id == user.id,
        UserStoreAccess.is_default == True,
        UserStoreAccess.is_active == True
    ).first()
    
    if access:
        return access.store_id
    
    # Sinon, premier magasin accessible
    access = db.query(UserStoreAccess).filter(
        UserStoreAccess.user_id == user.id,
        UserStoreAccess.is_active == True
    ).first()
    
    return access.store_id if access else None
