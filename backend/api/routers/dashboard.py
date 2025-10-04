# backend/routers/dashboard.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from db import SessionLocal

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)

# ==============================
# Dépendance DB
# ==============================
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ==============================
# Marges brutes par produit
# ==============================
@router.get("/margins")
def get_margins(db: Session = Depends(get_db)):
    """
    Retourne la marge brute par produit (vue SQL `dashboard_global`).
    """
    try:
        rows = db.execute(text("SELECT * FROM dashboard_global;")).mappings().all()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la récupération des marges : {str(e)}")

    return {"margins": [dict(row) for row in rows]}


# ==============================
# Top 5 fournisseurs
# ==============================
@router.get("/suppliers/top5")
def get_top_suppliers(db: Session = Depends(get_db)):
    """
    Retourne le top 5 des fournisseurs (CA & marges) via `dashboard_suppliers_top5`.
    """
    try:
        rows = db.execute(text("SELECT * FROM dashboard_suppliers_top5;")).mappings().all()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la récupération des fournisseurs : {str(e)}")

    return {"suppliers": [dict(row) for row in rows]}


# ==============================
# Top 5 produits
# ==============================
@router.get("/products/top5")
def get_top_products(db: Session = Depends(get_db)):
    """
    Retourne le top 5 des produits (CA & marge brute) via `dashboard_products_top5`.
    """
    try:
        rows = db.execute(text("SELECT * FROM dashboard_products_top5;")).mappings().all()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la récupération des produits : {str(e)}")

    return {"products": [dict(row) for row in rows]}


# ==============================
# Vue d’ensemble
# ==============================
@router.get("/overview")
def get_overview(db: Session = Depends(get_db)):
    """
    Vue d’ensemble : totaux + top 3 produits.
    Donne le CA total, la marge totale, le taux de marge et les 3 meilleurs produits.
    """
    try:
        totals = db.execute(text("SELECT * FROM dashboard_totals;")).mappings().first()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la récupération des totaux : {str(e)}")

    if not totals:
        raise HTTPException(status_code=404, detail="Pas de données disponibles")

    try:
        top_products = db.execute(text("""
            SELECT product_name, SUM(real_revenue) AS sales
            FROM dashboard_global
            GROUP BY product_name
            ORDER BY sales DESC
            LIMIT 3;
        """)).mappings().all()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la récupération du top produits : {str(e)}")

    return {
        "total_sales": float(totals.get("total_sales") or 0.0),
        "total_margin": float(totals.get("total_margin") or 0.0),
        "margin_rate": float(totals.get("margin_rate") or 0.0),
        "top_products": [
            {"product": row["product_name"], "sales": float(row["sales"] or 0.0)}
            for row in top_products
        ],
    }
