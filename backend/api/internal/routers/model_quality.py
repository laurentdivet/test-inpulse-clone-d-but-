#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
📊 API Internal - Qualité des Prévisions (Phase 1)
------------------------------------------------------------
Endpoints pour visualiser et analyser la qualité du modèle :
 - Métriques par run (RMSE, MAE, MAPE, R²)
 - Historique des métriques
 - Comparaison inter-périodes
 - Drift detection (dégradation du modèle)
============================================================
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import json

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func, and_, desc
from sqlalchemy.orm import Session

from backend.db import get_db
from backend.models.pipeline_run import PipelineRun

logger = logging.getLogger("api.internal.model_quality")

router = APIRouter(
    prefix="/api/internal/monitoring/model-quality",
    tags=["Model Quality"],
    responses={404: {"description": "Ressource non trouvée"}},
)


# ============================================================
# 1️⃣ Dernières métriques du modèle
# ============================================================

@router.get("/latest", summary="Dernières métriques de qualité du modèle")
def get_latest_metrics(
    db: Session = Depends(get_db),
    run_type: Optional[str] = Query(None, description="Filtrer par type de run")
):
    """
    Retourne les métriques du dernier run avec métriques disponibles :
    - RMSE (Root Mean Squared Error)
    - MAE (Mean Absolute Error)
    - MAPE (Mean Absolute Percentage Error)
    - R² (Coefficient de détermination)
    """
    
    run2_query = select(PipelineRun).where(
            and_(
                PipelineRun.status == "SUCCESS",
    latest_run = db.scalar(query)
    
    if not latest_run:
        return {
            "message": "Aucun run SUCCESS disponible",
            "metrics": None
        }
    
    # Parser les métriques JSON
    try:
        metrics = json.loads(latest_run.metrics) if isinstance(latest_run.metrics, str) else latest_run.metrics
    except:
        metrics = latest_run.metrics
    
    return {
        "run_id": latest_run.id,
        "run_type": latest_run.run_type,
        "start_time": latest_run.start_time.isoformat() if latest_run.start_time else None,
        "duration_seconds": latest_run.duration_seconds,
        "metrics": metrics,
        "interpretation": _interpret_metrics(metrics) if metrics else None
    }


# ============================================================
# 2️⃣ Historique des métriques
# ============================================================

@router.get("/history", summary="Historique des métriques de qualité")
def get_metrics_history(
    db: Session = Depends(get_db),
    days: int = Query(30, ge=7, le=365, description="Nombre de jours"),
    run_type: Optional[str] = Query(None, description="Filtrer par type de run")
):
    """
    Retourne l'évolution des métriques dans le temps :
    - Permet de détecter une dégradation du modèle
    - Visualiser l'impact des re-entraînements
    """
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    
    runs_query = select(PipelineRun).where(
        and_(
            PipelineRun.status == "SUCCESS",
            PipelineRun.start_time >= start_date
        )
    )
    
    if run_type:
        query = query.where(PipelineRun.run_type == run_type)
    
    query = query.order_by(PipelineRun.start_time)
    
    runs = db.scalars(query).all()
    
    history = []
    for run in runs:
        try:
            metrics = json.loads(run.metrics) if isinstance(run.metrics, str) else run.metrics
        except:
            metrics = run.metrics
        
        if metrics:
            history.append({
                "run_id": run.id,
                "run_type": run.run_type,
                "date": run.start_time.isoformat() if run.start_time else None,
                "rmse": metrics.get("rmse"),
                "mae": metrics.get("mae"),
                "mape": metrics.get("mape"),
                "r2": metrics.get("r2")
            })
    
    # Calculer moyennes
    if history:
        avg_rmse = sum(h["rmse"] for h in history if h.get("rmse")) / len([h for h in history if h.get("rmse")])
        avg_mae = sum(h["mae"] for h in history if h.get("mae")) / len([h for h in history if h.get("mae")])
        avg_mape = sum(h["mape"] for h in history if h.get("mape")) / len([h for h in history if h.get("mape")])
        avg_r2 = sum(h["r2"] for h in history if h.get("r2")) / len([h for h in history if h.get("r2")])
    else:
        avg_rmse = avg_mae = avg_mape = avg_r2 = None
    
    return {
        "period": {
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "days": days
        },
        "runs_count": len(history),
        "averages": {
            "rmse": round(avg_rmse, 4) if avg_rmse else None,
            "mae": round(avg_mae, 4) if avg_mae else None,
            "mape": round(avg_mape, 2) if avg_mape else None,
            "r2": round(avg_r2, 4) if avg_r2 else None
        },
        "history": history
    }


# ============================================================
# 3️⃣ Comparaison inter-périodes
# ============================================================

@router.get("/compare", summary="Comparaison des métriques entre périodes")
def compare_periods(
    db: Session = Depends(get_db),
    period1_days: int = Query(7, description="Durée période 1 (récente)"),
    period2_days: int = Query(30, description="Durée période 2 (ancienne)")
):
    """
    Compare les métriques entre deux périodes :
    - Période récente vs période ancienne
    - Détecte une amélioration ou dégradation
    """
    
    now = datetime.now()
    
    # Période 1 (récente)
    period1_start = now - timedelta(days=period1_days)
    period1_runs = db.scalars(
        select(PipelineRun).where(
            and_(
                PipelineRun.status == "SUCCESS",
                PipelineRun.metrics.isnot(None),
                PipelineRun.start_time >= period1_start
            )
        )
    ).all()
    
    # Période 2 (ancienne)
    period2_start = now - timedelta(days=period2_days)
    period2_end = period1_start
    period2_runs = db.scalars(
        select(PipelineRun).where(
            and_(
                PipelineRun.status == "SUCCESS",
                PipelineRun.metrics.isnot(None),
                PipelineRun.start_time.between(period2_start, period2_end)
            )
        )
    ).all()
    
    def extract_avg_metrics(runs):
        metrics_list = []
        for run in runs:
            try:
                m = json.loads(run.metrics) if isinstance(run.metrics, str) else run.metrics
                if m:
                    metrics_list.append(m)
            except:
                continue
        
        if not metrics_list:
            return None
        
        return {
            "rmse": sum(m.get("rmse", 0) for m in metrics_list) / len(metrics_list),
            "mae": sum(m.get("mae", 0) for m in metrics_list) / len(metrics_list),
            "mape": sum(m.get("mape", 0) for m in metrics_list) / len(metrics_list),
            "r2": sum(m.get("r2", 0) for m in metrics_list) / len(metrics_list)
        }
    
    period1_avg = extract_avg_metrics(period1_runs)
    period2_avg = extract_avg_metrics(period2_runs)
    
    # Calculer évolution
    evolution = {}
    if period1_avg and period2_avg:
        for metric in ["rmse", "mae", "mape", "r2"]:
            val1 = period1_avg.get(metric, 0)
            val2 = period2_avg.get(metric, 0)
            
            if val2 != 0:
                change_pct = ((val1 - val2) / val2) * 100
            else:
                change_pct = 0
            
            # Pour RMSE, MAE, MAPE : diminution = amélioration
            # Pour R² : augmentation = amélioration
            if metric == "r2":
                is_improvement = change_pct > 0
            else:
                is_improvement = change_pct < 0
            
            evolution[metric] = {
                "change_pct": round(change_pct, 2),
                "is_improvement": is_improvement
            }
    
    return {
        "period1": {
            "label": f"Derniers {period1_days} jours",
            "runs_count": len(period1_runs),
            "avg_metrics": {k: round(v, 4) for k, v in period1_avg.items()} if period1_avg else None
        },
        "period2": {
            "label": f"{period2_days} à {period1_days} jours",
            "runs_count": len(period2_runs),
            "avg_metrics": {k: round(v, 4) for k, v in period2_avg.items()} if period2_avg else None
        },
        "evolution": evolution,
        "overall_trend": _assess_trend(evolution) if evolution else None
    }


# ============================================================
# 4️⃣ Détection de drift (dégradation)
# ============================================================

@router.get("/drift-detection", summary="Détection de drift du modèle")
def detect_model_drift(
    db: Session = Depends(get_db),
    threshold_pct: float = Query(10.0, description="Seuil d'alerte (% dégradation)")
):
    """
    Détecte si le modèle se dégrade dans le temps :
    - Compare les 3 derniers runs vs moyenne historique
    - Alerte si dégradation > seuil
    """
    
    # 3 derniers runs
    all_runs = db.scalars(
        select(PipelineRun)
        .where(
            and_(
                PipelineRun.status == "SUCCESS",
        .limit(3)
    ).all()
    
    # Runs historiques (30 derniers jours, excluant les 3 derniers)
    cutoff_date = datetime.now() - timedelta(days=30)
    historical_runs = db.scalars(
        select(PipelineRun)
        .where(
            and_(
                PipelineRun.status == "SUCCESS",
                PipelineRun.metrics.isnot(None),
                PipelineRun.start_time >= cutoff_date
            )
        )
        .order_by(desc(PipelineRun.start_time))
        .offset(3)
        .limit(50)
    ).all()
    
    def avg_metric(runs, metric_name):
        values = []
        for run in runs:
            try:
                m = json.loads(run.metrics) if isinstance(run.metrics, str) else run.metrics
                if m and metric_name in m:
                    values.append(m[metric_name])
            except:
                continue
        return sum(values) / len(values) if values else None
    
    recent_mape = avg_metric(recent_runs, "mape")
    historical_mape = avg_metric(historical_runs, "mape")
    
    drift_detected = False
    drift_pct = 0.0
    
    if recent_mape and historical_mape:
        drift_pct = ((recent_mape - historical_mape) / historical_mape) * 100
        drift_detected = drift_pct > threshold_pct
    
    return {
        "recent_runs_count": len(recent_runs),
        "historical_runs_count": len(historical_runs),
        "recent_mape": round(recent_mape, 2) if recent_mape else None,
        "historical_mape": round(historical_mape, 2) if historical_mape else None,
        "drift_pct": round(drift_pct, 2),
        "drift_detected": drift_detected,
        "threshold_pct": threshold_pct,
        "recommendation": _drift_recommendation(drift_detected, drift_pct)
    }


# ============================================================
# Helpers
# ============================================================

def _interpret_metrics(metrics: Dict) -> Dict:
    """Interprète les métriques et donne un avis."""
    
    if not metrics:
        return None
    
    mape = metrics.get("mape", 100)
    r2 = metrics.get("r2", 0)
    
    # Qualité basée sur MAPE
    if mape < 5:
        quality = "Excellent"
    elif mape < 10:
        quality = "Très bon"
    elif mape < 15:
        quality = "Bon"
    elif mape < 25:
        quality = "Acceptable"
    else:
        quality = "Faible"
    
    # Capacité prédictive (R²)
    if r2 > 0.9:
        predictive_power = "Très élevé"
    elif r2 > 0.75:
        predictive_power = "Élevé"
    elif r2 > 0.5:
        predictive_power = "Moyen"
    else:
        predictive_power = "Faible"
    
    return {
        "quality": quality,
        "predictive_power": predictive_power,
        "mape_interpretation": f"En moyenne, les prévisions dévient de {mape:.1f}% de la réalité",
        "r2_interpretation": f"Le modèle explique {r2*100:.1f}% de la variance"
    }


def _assess_trend(evolution: Dict) -> str:
    """Évalue la tendance globale."""
    
    if not evolution:
        return "Indéterminé"
    
    improvements = sum(1 for v in evolution.values() if v.get("is_improvement"))
    total = len(evolution)
    
    if improvements >= total * 0.75:
        return "Amélioration significative"
    elif improvements >= total * 0.5:
        return "Amélioration modérée"
    elif improvements <= total * 0.25:
        return "Dégradation significative"
    else:
        return "Stable"


def _drift_recommendation(drift_detected: bool, drift_pct: float) -> str:
    """Recommandation basée sur le drift."""
    
    if not drift_detected:
        return "✅ Modèle stable, pas d'action requise"
    
    if drift_pct > 20:
        return "🔴 Re-entraînement urgent recommandé"
    elif drift_pct > 10:
        return "🟡 Re-entraînement recommandé prochainement"
    else:
        return "⚠️ Surveiller l'évolution"
