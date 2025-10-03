from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from db import SessionLocal

router = APIRouter()

# Dépendance DB
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# === Marges brutes par produit ===
@router.get("/margins")
def get_margins(db: Session = Depends(get_db)):
    """
    Retourne la marge brute par produit (via la vue SQL `dashboard_global`).
    """
    rows = db.execute(text("SELECT * FROM dashboard_global;")).mappings().all()
    return {"margins": [dict(row) for row in rows]}


# === Top 5 fournisseurs ===
@router.get("/suppliers/top5")
def get_top_suppliers(db: Session = Depends(get_db)):
    """
    Retourne le top 5 des fournisseurs (CA & marges) via la vue SQL `dashboard_suppliers_top5`.
    """
    rows = db.execute(text("SELECT * FROM dashboard_suppliers_top5;")).mappings().all()
    return {"suppliers": [dict(row) for row in rows]}


# === Top 5 produits ===
@router.get("/products/top5")
def get_top_products(db: Session = Depends(get_db)):
    """
    Retourne le top 5 des produits par CA et marge brute via la vue SQL `dashboard_products_top5`.
    """
    rows = db.execute(text("SELECT * FROM dashboard_products_top5;")).mappings().all()
    return {"products": [dict(row) for row in rows]}


# === Vue d’ensemble ===
@router.get("/overview")
def get_overview(db: Session = Depends(get_db)):
    # Totaux globaux
    totals = db.execute(text("SELECT * FROM dashboard_totals;")).mappings().first()

    # Top 3 produits
    top_products = db.execute(text("""
        SELECT product_name, SUM(real_revenue) AS sales
        FROM dashboard_global
        GROUP BY product_name
        ORDER BY sales DESC
        LIMIT 3;
    """)).mappings().all()

    return {
        "total_sales": float(totals["total_sales"] or 0),
        "total_margin": float(totals["total_margin"] or 0),
        "margin_rate": float(totals["margin_rate"] or 0),
        "top_products": [
            {"product": row["product_name"], "sales": float(row["sales"] or 0)}
            for row in top_products
        ]
    }
