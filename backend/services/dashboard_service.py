# backend/services/dashboard_service.py
from __future__ import annotations

from datetime import date, timedelta
from typing import Any, Dict, List, Optional

from sqlalchemy import text
from sqlalchemy.orm import Session


# -----------------------------
# Helpers
# -----------------------------
def _rows_to_dicts(rows) -> List[Dict[str, Any]]:
    return [dict(r) for r in rows]


# -----------------------------
# Overview (totaux globaux)
# -----------------------------
def get_overview(db: Session) -> Dict[str, float]:
    """
    Lit la vue `dashboard_totals` et retourne :
      - total_sales
      - total_margin
      - margin_rate
    """
    row = db.execute(text("SELECT * FROM dashboard_totals;")).mappings().first()
    if not row:
        return {"total_sales": 0.0, "total_margin": 0.0, "margin_rate": 0.0}

    return {
        "total_sales": float(row.get("total_sales") or 0.0),
        "total_margin": float(row.get("total_margin") or 0.0),
        "margin_rate": float(row.get("margin_rate") or 0.0),
    }


# -----------------------------
# Marges par produit (vue globale)
# -----------------------------
def get_margins_by_product(db: Session, q: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Lit la vue `dashboard_global` (agrégat par produit).
    Optionnel : filtre q (LIKE) sur `product_name`.
    """
    if q:
        rows = db.execute(
            text(
                """
                SELECT *
                FROM dashboard_global
                WHERE product_name LIKE :q
                ORDER BY real_revenue DESC
                """
            ),
            {"q": f"%{q}%"},
        ).mappings().all()
    else:
        rows = db.execute(
            text(
                """
                SELECT *
                FROM dashboard_global
                ORDER BY real_revenue DESC
                """
            )
        ).mappings().all()

    # Normalisation floats
    out = []
    for r in rows:
        d = dict(r)
        for k in ("real_revenue", "recipe_cost", "gross_margin", "margin_rate"):
            if k in d:
                d[k] = float(d[k] or 0.0)
        out.append(d)
    return out


# -----------------------------
# Top produits
# -----------------------------
def get_top_products(
    db: Session,
    limit: int = 5,
    ranking_type: Optional[str] = None,  # "TOP_CA" | "TOP_MARGIN" | None -> renvoie les deux
) -> Dict[str, List[Dict[str, Any]]]:
    """
    Lit la vue `dashboard_products_top5`.
    Si ranking_type est None : renvoie les deux listes (CA & Marge).
    Sinon, renvoie uniquement la liste correspondante.
    """
    rows = db.execute(text("SELECT * FROM dashboard_products_top5;")).mappings().all()
    items = _rows_to_dicts(rows)

    # Split by type
    top_ca = []
    top_margin = []
    for it in items:
        if it.get("ranking_type") == "TOP_CA":
            top_ca.append(
                {
                    "product_name": it["product_name"],
                    "total_revenue": float(it.get("total_revenue") or 0.0),
                    "gross_margin": float(it.get("gross_margin") or 0.0),
                }
            )
        elif it.get("ranking_type") == "TOP_MARGIN":
            top_margin.append(
                {
                    "product_name": it["product_name"],
                    "total_revenue": float(it.get("total_revenue") or 0.0),
                    "gross_margin": float(it.get("gross_margin") or 0.0),
                }
            )

    # Trim to limit (au cas où la vue en renvoie plus)
    top_ca = top_ca[:limit]
    top_margin = top_margin[:limit]

    if ranking_type == "TOP_CA":
        return {"top_ca": top_ca}
    if ranking_type == "TOP_MARGIN":
        return {"top_margin": top_margin}
    return {"top_ca": top_ca, "top_margin": top_margin}


# -----------------------------
# Top fournisseurs
# -----------------------------
def get_top_suppliers(
    db: Session,
    limit: int = 5,
    ranking_type: Optional[str] = None,  # "TOP_SPENT" | "TOP_PURCHASES" | "TOP_ORDERS" | None
) -> Dict[str, List[Dict[str, Any]]]:
    """
    Lit la vue `dashboard_suppliers_top5`.
    Si ranking_type est None : renvoie les trois listes.
    """
    rows = db.execute(text("SELECT * FROM dashboard_suppliers_top5;")).mappings().all()
    items = _rows_to_dicts(rows)

    buckets = {
        "TOP_SPENT": [],
        "TOP_PURCHASES": [],
        "TOP_ORDERS": [],
    }

    for it in items:
        key = it.get("ranking_type")
        if key in buckets:
            buckets[key].append(
                {
                    "supplier_name": it["supplier_name"],
                    "total_purchases": float(it.get("total_purchases") or 0.0),
                    "total_orders": float(it.get("total_orders") or 0.0),
                    "total_spent": float(it.get("total_spent") or 0.0),
                }
            )

    # Trim
    for k in buckets:
        buckets[k] = buckets[k][:limit]

    if ranking_type in buckets:
        return {ranking_type.lower(): buckets[ranking_type]}
    return {
        "top_spent": buckets["TOP_SPENT"],
        "top_purchases": buckets["TOP_PURCHASES"],
        "top_orders": buckets["TOP_ORDERS"],
    }


# -----------------------------
# Forecast overview (par jour / semaine / mois)
# -----------------------------
def get_forecast_overview(
    db: Session,
    start: Optional[date] = None,
    end: Optional[date] = None,
    group_by: str = "day",  # "day" | "week" | "month"
) -> List[Dict[str, Any]]:
    """
    Lit la vue `dashboard_forecast`.
    group_by: regroupe sur date (day), week (YYYY-WW) ou month (YYYY-MM).
    """
    col = "date"
    if group_by == "week":
        col = "week"
    elif group_by == "month":
        col = "month"

    base_sql = f"""
        SELECT {col} AS bucket, SUM(predicted_sales) AS predicted_sales
        FROM dashboard_forecast
        WHERE 1=1
    """
    params = {}
    if start:
        base_sql += " AND date >= :start"
        params["start"] = start
    if end:
        base_sql += " AND date <= :end"
        params["end"] = end

    base_sql += f" GROUP BY {col} ORDER BY {col};"
    rows = db.execute(text(base_sql), params).mappings().all()

    return [
        {"bucket": r["bucket"], "predicted_sales": float(r.get("predicted_sales") or 0.0)}
        for r in rows
    ]


# -----------------------------
# Pipeline runs status
# -----------------------------
def get_pipeline_status(
    db: Session,
    since_days: int = 14,
) -> List[Dict[str, Any]]:
    """
    Lit la vue `dashboard_pipeline_runs` (succès, échecs, durée moyenne, dernier statut).
    since_days: nombre de jours récents à retourner.
    """
    since = date.today() - timedelta(days=since_days)

    rows = db.execute(
        text(
            """
            SELECT
                run_date,
                run_type,
                total_runs,
                success_runs,
                failed_runs,
                success_rate,
                avg_duration,
                last_status,
                last_started_at,
                last_finished_at
            FROM dashboard_pipeline_runs
            WHERE run_date >= :since
            ORDER BY run_date DESC, run_type
            """
        ),
        {"since": since},
    ).mappings().all()

    out = []
    for r in rows:
        d = dict(r)
        for k in ("success_rate", "avg_duration"):
            d[k] = float(d.get(k) or 0.0)
        for k in ("total_runs", "success_runs", "failed_runs"):
            d[k] = int(d.get(k) or 0)
        out.append(d)
    return out
