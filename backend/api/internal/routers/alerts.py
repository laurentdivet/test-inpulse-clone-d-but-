#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📡 Router : Alerts Monitoring
------------------------------------------------------------
Expose les endpoints pour consulter et gérer les alertes
générées par le monitoring MLOps (pipeline, cron, routes...).

Endpoints :
 - GET  /monitoring/alerts        → liste paginée & filtrable
 - POST /monitoring/alerts        → enregistre une nouvelle alerte
 - DELETE /monitoring/alerts/{id} → supprime une alerte
============================================================
"""

import logging
from typing import Optional
from fastapi import APIRouter, HTTPException, Query, status, Depends
from sqlalchemy.orm import Session
from sqlalchemy import select, desc

from backend.db import get_db
from backend.models.alert_log import AlertLog

router = APIRouter(prefix="/monitoring/alerts", tags=["Monitoring Alerts"])
logger = logging.getLogger("alerts_router")

# ============================================================
# 🧾 GET - Liste paginée / filtrée des alertes
# ============================================================
@router.get("/", response_model=list[dict])
def list_alerts(
    db: Session = Depends(get_db),
    level: Optional[str] = Query(None, description="Filtrer par niveau (INFO, WARNING, ERROR, CRITICAL)"),
    source: Optional[str] = Query(None, description="Filtrer par source (pipeline, cron, etc.)"),
    limit: int = Query(50, le=200, description="Nombre maximum d’alertes à retourner"),
    offset: int = Query(0, ge=0, description="Décalage de pagination"),
):
    """Retourne la liste des alertes enregistrées, triées par date descendante."""
    stmt = select(AlertLog).order_by(desc(AlertLog.created_at))

    if level:
        stmt = stmt.where(AlertLog.level == level.upper())
    if source:
        stmt = stmt.where(AlertLog.source == source)

    alerts = db.execute(stmt.limit(limit).offset(offset)).scalars().all()

    return [
        {
            "id": a.id,
            "created_at": a.created_at.isoformat() if a.created_at else None,
            "level": a.level,
            "source": a.source,
            "message": a.message,
            "sent_to": a.sent_to,
            "status": a.status,
        }
        for a in alerts
    ]


# ============================================================
# 📨 POST - Création d’une nouvelle alerte
# ============================================================
@router.post("/", status_code=status.HTTP_201_CREATED)
def create_alert(payload: dict, db: Session = Depends(get_db)):
    """
    Enregistre une nouvelle alerte (utilisé par notify_all.sh ou le backend).
    Exemple payload :
    {
        "level": "ERROR",
        "source": "pipeline",
        "message": "Échec du run nightly",
        "sent_to": "slack,email",
        "status": "sent"
    }
    """
    try:
        new_alert = AlertLog(
            level=payload.get("level", "INFO").upper(),
            source=payload.get("source", "system"),
            message=payload.get("message", "Aucune description fournie."),
            sent_to=payload.get("sent_to"),
            status=payload.get("status", "sent"),
            extra=payload.get("extra"),
        )
        db.add(new_alert)
        db.commit()
        db.refresh(new_alert)
        logger.info(f"🆕 Alerte créée : {new_alert}")
        return {"id": new_alert.id, "status": "created"}
    except Exception as e:
        db.rollback()
        logger.error(f"❌ Erreur lors de la création d’une alerte : {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================
# ❌ DELETE - Suppression d’une alerte
# ============================================================
@router.delete("/{alert_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_alert(alert_id: int, db: Session = Depends(get_db)):
    """Supprime une alerte spécifique de la base."""
    alert = db.get(AlertLog, alert_id)
    if not alert:
        raise HTTPException(status_code=404, detail="Alerte introuvable.")
    db.delete(alert)
    db.commit()
    logger.info(f"🗑️ Alerte supprimée : {alert_id}")
    return None
