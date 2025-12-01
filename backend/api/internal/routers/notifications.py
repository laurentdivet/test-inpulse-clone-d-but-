#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📬 API Internal - Notifications & Alertes (Phase 3)
------------------------------------------------------------
Gestion des notifications système :
 - Lister notifications
 - Marquer comme lue
 - Archiver/Ignorer
 - Créer alertes automatiques
 - Statistiques notifications
============================================================
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import select, func, and_, or_, desc
from sqlalchemy.orm import Session

from backend.db import get_db
from backend.models.notification import (
    Notification, 
    NotificationType, 
    NotificationPriority, 
    NotificationStatus
)
from backend.models.inventory_item import InventoryItem
from backend.models.ingredient import Ingredient
from backend.models.supplier_order import SupplierOrder
from backend.models.reception_detail import ReceptionDetail
from backend.models.pipeline_run import PipelineRun

logger = logging.getLogger("api.internal.notifications")

router = APIRouter(
    prefix="/api/internal/notifications",
    tags=["Notifications"]
)


# ============================================================
# Pydantic Schemas
# ============================================================

class NotificationCreate(BaseModel):
    """Schema création notification."""
    type: str = Field(..., description="Type de notification")
    priority: str = Field("MEDIUM", description="Priorité")
    title: str = Field(..., description="Titre")
    message: str = Field(..., description="Message")
    store_id: int | None = Field(None, description="Magasin")
    user_id: int | None = Field(None, description="Utilisateur")
    metadata: dict | None = Field(None, description="Métadonnées")  # Garde le nom 'metadata' pour l'API
    action_url: str | None = Field(None, description="URL action")
    action_label: str | None = Field(None, description="Libellé action")
    expires_at: datetime | None = Field(None, description="Date expiration")


# ============================================================
# 1. ENDPOINT : Lister notifications
# ============================================================

@router.get(
    "",
    summary="📋 Lister notifications",
    description="Récupère les notifications avec filtres"
)
def list_notifications(
    user_id: int | None = Query(None, description="Filtrer par utilisateur"),
    store_id: int | None = Query(None, description="Filtrer par magasin"),
    status: str | None = Query(None, description="Filtrer par statut (UNREAD, READ, etc.)"),
    priority: str | None = Query(None, description="Filtrer par priorité"),
    type: str | None = Query(None, description="Filtrer par type"),
    include_expired: bool = Query(False, description="Inclure notifications expirées"),
    limit: int = Query(50, description="Nombre max de résultats"),
    offset: int = Query(0, description="Décalage pagination"),
    db: Session = Depends(get_db)
):
    """
    Liste les notifications avec filtres optionnels.
    
    Par défaut, exclut les notifications expirées.
    """
    
    logger.info(f"📋 Liste notifications (user={user_id}, store={store_id}, status={status})")
    
    # Construire query
    query = select(Notification).order_by(desc(Notification.created_at))
    
    # Filtres
    if user_id:
        query = query.where(
            or_(Notification.user_id == user_id, Notification.user_id.is_(None))
        )
    
    if store_id:
        query = query.where(
            or_(Notification.store_id == store_id, Notification.store_id.is_(None))
        )
    
    if status:
        query = query.where(Notification.status == status)
    
    if priority:
        query = query.where(Notification.priority == priority)
    
    if type:
        query = query.where(Notification.type == type)
    
    if not include_expired:
        query = query.where(
            or_(
                Notification.expires_at.is_(None),
                Notification.expires_at > datetime.now()
            )
        )
    
    # Pagination
    query = query.limit(limit).offset(offset)
    
    notifications = db.scalars(query).all()
    
    # Count total
    count_query = select(func.count(Notification.id))
    if user_id:
        count_query = count_query.where(
            or_(Notification.user_id == user_id, Notification.user_id.is_(None))
        )
    if store_id:
        count_query = count_query.where(
            or_(Notification.store_id == store_id, Notification.store_id.is_(None))
        )
    if status:
        count_query = count_query.where(Notification.status == status)
    
    total = db.scalar(count_query)
    
    logger.info(f"   ✅ {len(notifications)} notifications trouvées (total={total})")
    
    return {
        "notifications": [n.as_dict() for n in notifications],
        "total": total,
        "limit": limit,
        "offset": offset
    }


# ============================================================
# 2. ENDPOINT : Créer notification
# ============================================================

@router.post(
    "",
    summary="➕ Créer notification",
    description="Crée une nouvelle notification"
)
def create_notification(
    data: NotificationCreate,
    db: Session = Depends(get_db)
):
    """Crée une nouvelle notification."""
    
    logger.info(f"➕ Création notification type={data.type} priority={data.priority}")
    
    notification = Notification(
        type=data.type,
        priority=data.priority,
        status=NotificationStatus.UNREAD.value,
        title=data.title,
        message=data.message,
        store_id=data.store_id,
        user_id=data.user_id,
        context_data=data.metadata,
        action_url=data.action_url,
        action_label=data.action_label,
        expires_at=data.expires_at,
        created_at=datetime.now()
    )
    
    db.add(notification)
    db.commit()
    db.refresh(notification)
    
    logger.info(f"   ✅ Notification créée : {notification.id}")
    
    return {
        "notification_id": notification.id,
        "notification": notification.as_dict()
    }


# ============================================================
# 3. ENDPOINT : Marquer comme lue
# ============================================================

@router.put(
    "/{notification_id}/read",
    summary="👁️ Marquer comme lue",
    description="Marque une notification comme lue"
)
def mark_as_read(
    notification_id: int,
    db: Session = Depends(get_db)
):
    """Marque une notification comme lue."""
    
    notification = db.get(Notification, notification_id)
    
    if not notification:
        raise HTTPException(status_code=404, detail="Notification non trouvée")
    
    notification.mark_as_read()
    db.commit()
    
    logger.info(f"👁️ Notification {notification_id} marquée comme lue")
    
    return {
        "notification": notification.as_dict()
    }


# ============================================================
# 4. ENDPOINT : Archiver notification
# ============================================================

@router.put(
    "/{notification_id}/archive",
    summary="📦 Archiver notification",
    description="Archive une notification"
)
def archive_notification(
    notification_id: int,
    db: Session = Depends(get_db)
):
    """Archive une notification."""
    
    notification = db.get(Notification, notification_id)
    
    if not notification:
        raise HTTPException(status_code=404, detail="Notification non trouvée")
    
    notification.archive()
    db.commit()
    
    logger.info(f"📦 Notification {notification_id} archivée")
    
    return {
        "notification": notification.as_dict()
    }


# ============================================================
# 5. ENDPOINT : Ignorer notification
# ============================================================

@router.put(
    "/{notification_id}/dismiss",
    summary="🚫 Ignorer notification",
    description="Ignore une notification"
)
def dismiss_notification(
    notification_id: int,
    db: Session = Depends(get_db)
):
    """Ignore une notification."""
    
    notification = db.get(Notification, notification_id)
    
    if not notification:
        raise HTTPException(status_code=404, detail="Notification non trouvée")
    
    notification.dismiss()
    db.commit()
    
    logger.info(f"🚫 Notification {notification_id} ignorée")
    
    return {
        "notification": notification.as_dict()
    }


# ============================================================
# 6. ENDPOINT : Marquer toutes comme lues
# ============================================================

@router.put(
    "/mark-all-read",
    summary="👁️ Marquer toutes comme lues",
    description="Marque toutes les notifications comme lues pour un utilisateur"
)
def mark_all_as_read(
    user_id: int | None = Query(None, description="Utilisateur"),
    store_id: int | None = Query(None, description="Magasin"),
    db: Session = Depends(get_db)
):
    """Marque toutes les notifications comme lues."""
    
    query = select(Notification).where(
        Notification.status == NotificationStatus.UNREAD.value
    )
    
    if user_id:
        query = query.where(
            or_(Notification.user_id == user_id, Notification.user_id.is_(None))
        )
    
    if store_id:
        query = query.where(
            or_(Notification.store_id == store_id, Notification.store_id.is_(None))
        )
    
    notifications = db.scalars(query).all()
    
    for notification in notifications:
        notification.mark_as_read()
    
    db.commit()
    
    logger.info(f"👁️ {len(notifications)} notifications marquées comme lues")
    
    return {
        "count": len(notifications),
        "message": f"{len(notifications)} notifications marquées comme lues"
    }


# ============================================================
# 7. ENDPOINT : Statistiques notifications
# ============================================================

@router.get(
    "/stats",
    summary="📊 Statistiques notifications",
    description="Statistiques des notifications par type, priorité, statut"
)
def get_notifications_stats(
    user_id: int | None = Query(None, description="Utilisateur"),
    store_id: int | None = Query(None, description="Magasin"),
    days: int = Query(7, description="Nombre de jours"),
    db: Session = Depends(get_db)
):
    """Statistiques des notifications."""
    
    logger.info(f"📊 Stats notifications (user={user_id}, store={store_id}, days={days})")
    
    start_date = datetime.now() - timedelta(days=days)
    
    query = select(Notification).where(Notification.created_at >= start_date)
    
    if user_id:
        query = query.where(
            or_(Notification.user_id == user_id, Notification.user_id.is_(None))
        )
    
    if store_id:
        query = query.where(
            or_(Notification.store_id == store_id, Notification.store_id.is_(None))
        )
    
    notifications = db.scalars(query).all()
    
    # Stats par type
    by_type = {}
    for n in notifications:
        by_type[n.type] = by_type.get(n.type, 0) + 1
    
    # Stats par priorité
    by_priority = {}
    for n in notifications:
        by_priority[n.priority] = by_priority.get(n.priority, 0) + 1
    
    # Stats par statut
    by_status = {}
    for n in notifications:
        by_status[n.status] = by_status.get(n.status, 0) + 1
    
    # Count unread
    unread_count = sum(1 for n in notifications if n.is_unread())
    
    logger.info(f"   ✅ Stats : {len(notifications)} notifications, {unread_count} non lues")
    
    return {
        "period": {
            "start_date": start_date.isoformat(),
            "end_date": datetime.now().isoformat(),
            "days": days
        },
        "total": len(notifications),
        "unread_count": unread_count,
        "by_type": by_type,
        "by_priority": by_priority,
        "by_status": by_status
    }


# ============================================================
# 8. ENDPOINT : Générer alertes stocks critiques
# ============================================================

@router.post(
    "/alerts/generate-stock",
    summary="🚨 Générer alertes stocks",
    description="Génère des notifications pour les stocks critiques"
)
def generate_stock_alerts(
    store_id: int | None = Query(None, description="Magasin"),
    db: Session = Depends(get_db)
):
    """
    Génère des notifications pour les stocks critiques.
    
    Logique :
    - CRITICAL : stock < 20% du min_quantity
    - HIGH : stock < 50% du min_quantity
    - MEDIUM : stock < min_quantity
    """
    
    logger.info(f"🚨 Génération alertes stocks (store={store_id})")
    
    query = select(InventoryItem).where(
        InventoryItem.reference_type == "ingredient"
    )
    
    if store_id:
        query = query.where(InventoryItem.store_id == store_id)
    
    inventory_items = db.scalars(query).all()
    
    alerts_created = 0
    
    for item in inventory_items:
        # Récupérer ingrédient pour min_quantity
        ingredient = db.scalar(
            select(Ingredient).where(Ingredient.name == item.reference_name).limit(1)
        )
        
        if not ingredient:
            continue
        
        # Pas de seuil défini
        if not hasattr(ingredient, 'min_quantity') or not ingredient.min_quantity:
            continue
        
        min_qty = float(ingredient.min_quantity)
        current_qty = float(item.quantity)
        
        # Déterminer priorité
        priority = None
        if current_qty < min_qty * 0.2:
            priority = NotificationPriority.CRITICAL
        elif current_qty < min_qty * 0.5:
            priority = NotificationPriority.HIGH
        elif current_qty < min_qty:
            priority = NotificationPriority.MEDIUM
        
        if priority:
            # Vérifier si alerte existe déjà (dernières 24h)
            existing = db.scalar(
                select(Notification).where(
                    and_(
                        Notification.type == NotificationType.STOCK_CRITICAL.value,
                        Notification.store_id == item.store_id,
                        Notification.context_data["ingredient_id"].as_integer() == ingredient.id,
                        Notification.created_at >= datetime.now() - timedelta(hours=24)
                    )
                ).limit(1)
            )
            
            if not existing:
                notification = Notification(
                    type=NotificationType.STOCK_CRITICAL.value,
                    priority=priority.value,
                    status=NotificationStatus.UNREAD.value,
                    title=f"⚠️ Stock critique : {ingredient.name}",
                    message=f"Stock actuel : {current_qty:.2f} {ingredient.unit} (seuil : {min_qty:.2f})",
                    store_id=item.store_id,
                    context_data={
                        "ingredient_id": ingredient.id,
                        "current_stock": current_qty,
                        "min_quantity": min_qty,
                        "percentage": (current_qty / min_qty * 100) if min_qty > 0 else 0
                    },
                    action_url=f"/api/internal/purchases/suggestions",
                    action_label="Voir suggestions d'achat",
                    expires_at=datetime.now() + timedelta(days=7),
                    created_at=datetime.now()
                )
                
                db.add(notification)
                alerts_created += 1
    
    db.commit()
    
    logger.info(f"   ✅ {alerts_created} alertes stocks créées")
    
    return {
        "alerts_created": alerts_created,
        "message": f"{alerts_created} nouvelles alertes générées"
    }


# ============================================================
# 9. ENDPOINT : Générer alertes commandes urgentes
# ============================================================

@router.post(
    "/alerts/generate-purchases",
    summary="🚨 Générer alertes achats",
    description="Génère des notifications pour les commandes urgentes"
)
def generate_purchase_alerts(
    store_id: int | None = Query(None, description="Magasin"),
    db: Session = Depends(get_db)
):
    """
    Génère des notifications pour les commandes en attente.
    
    Logique :
    - CRITICAL : CONFIRMED depuis > 7 jours
    - HIGH : SENT depuis > 5 jours
    - MEDIUM : DRAFT depuis > 3 jours
    """
    
    logger.info(f"🚨 Génération alertes achats (store={store_id})")
    
    now = datetime.now()
    alerts_created = 0
    
    # Orders en attente
    query = select(SupplierOrder).where(
        SupplierOrder.status.in_(["DRAFT", "SENT", "CONFIRMED"])
    )
    
    if store_id:
        query = query.where(SupplierOrder.store_id == store_id)
    
    orders = db.scalars(query).all()
    
    for order in orders:
        days_old = (now - order.created_at).days
        priority = None
        
        if order.status == "CONFIRMED" and days_old > 7:
            priority = NotificationPriority.CRITICAL
        elif order.status == "SENT" and days_old > 5:
            priority = NotificationPriority.HIGH
        elif order.status == "DRAFT" and days_old > 3:
            priority = NotificationPriority.MEDIUM
        
        if priority:
            notification = Notification(
                type=NotificationType.PURCHASE_LATE.value,
                priority=priority.value,
                status=NotificationStatus.UNREAD.value,
                title=f"⏰ Commande {order.status} en retard",
                message=f"Commande #{order.id} créée il y a {days_old} jours",
                store_id=order.store_id,
                metadata={
                    "order_id": order.id,
                    "status": order.status,
                    "days_old": days_old
                },
                action_url=f"/api/internal/purchases/orders/{order.id}",
                action_label="Voir commande",
                expires_at=now + timedelta(days=3),
                created_at=now
            )
            
            db.add(notification)
            alerts_created += 1
    
    db.commit()
    
    logger.info(f"   ✅ {alerts_created} alertes achats créées")
    
    return {
        "alerts_created": alerts_created,
        "message": f"{alerts_created} nouvelles alertes générées"
    }
