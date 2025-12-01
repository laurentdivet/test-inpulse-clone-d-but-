#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
🤖 Script : Suggestions d'Achats Automatiques (Phase 2)
------------------------------------------------------------
Génère des suggestions de commandes fournisseurs basées sur :
 - Prévisions de ventes J+7
 - Stock actuel
 - Seuils de réapprovisionnement
 - Lead time fournisseur
 - Consommation théorique recettes
============================================================
"""

import sys
import os
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Dict, List
import logging

# Setup path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, "../.."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from sqlalchemy import select, func, and_
from sqlalchemy.orm import Session

from backend.db import SessionLocal
from backend.models.forecast_detail import ForecastDetail
from backend.models.menu_item import MenuItem
from backend.models.recipe import Recipe
from backend.models.recipe_ingredient import RecipeIngredient
from backend.models.ingredient import Ingredient
from backend.models.inventory_item import InventoryItem
from backend.models.supplier_item import SupplierItem
from backend.models.supplier import Supplier

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ============================================================
# Fonctions principales
# ============================================================

def calculate_theoretical_consumption(
    db: Session,
    days_ahead: int = 7,
    store_id: int | None = None
) -> Dict[int, float]:
    """
    Calcule la consommation théorique d'ingrédients basée sur les prévisions J+7.
    
    Returns:
        Dict[ingredient_id, quantité_nécessaire]
    """
    
    logger.info(f"📊 Calcul consommation théorique sur {days_ahead} jours...")
    
    # Période de prévision
    start_date = datetime.now().date()
    end_date = start_date + timedelta(days=days_ahead)
    
    # Récupérer les prévisions sur la période
    query = select(ForecastDetail).where(
        func.date(ForecastDetail.date).between(start_date, end_date)
    )
    
    if store_id:
        query = query.where(ForecastDetail.store_id == store_id)
    
    forecasts = db.scalars(query).all()
    
    logger.info(f"   → {len(forecasts)} prévisions trouvées")
    
    # Dictionnaire {ingredient_id: quantité_totale}
    consumption = {}
    
    for forecast in forecasts:
        # Récupérer le menu item et sa recette
        menu_item = db.get(MenuItem, forecast.menu_item_id)
        if not menu_item:
            continue
        
        # Récupérer la recette
        recipe = db.scalar(
            select(Recipe).where(Recipe.menu_item_id == menu_item.id).limit(1)
        )
        
        if not recipe:
            continue
        
        # Récupérer les ingrédients de la recette
        recipe_ingredients = db.scalars(
            select(RecipeIngredient).where(
                RecipeIngredient.recipe_id == recipe.id
            )
        ).all()
        
        # Calculer la consommation par ingrédient
        for ri in recipe_ingredients:
            ingredient_id = ri.ingredient_id
            
            # Quantité nécessaire = quantité_recette × quantité_prévue
            quantity_needed = float(ri.quantity) * float(forecast.predicted_quantity)
            
            if ingredient_id not in consumption:
                consumption[ingredient_id] = 0.0
            
            consumption[ingredient_id] += quantity_needed
    
    logger.info(f"   → {len(consumption)} ingrédients identifiés")
    
    return consumption


def get_current_stock(db: Session, store_id: int | None = None) -> Dict[int, float]:
    """
    Récupère le stock actuel par ingrédient.
    
    Returns:
        Dict[ingredient_id, quantité_en_stock]
    """
    
    logger.info("📦 Récupération stocks actuels...")
    
    query = select(InventoryItem).where(
        InventoryItem.reference_type == "ingredient"
    )
    
    if store_id:
        query = query.where(InventoryItem.store_id == store_id)
    
    inventory_items = db.scalars(query).all()
    
    stock = {}
    for item in inventory_items:
        if item.reference_name:
            # Trouver l'ingrédient correspondant
            ingredient = db.scalar(
                select(Ingredient).where(Ingredient.name == item.reference_name).limit(1)
            )
            
            if ingredient:
                stock[ingredient.id] = float(item.quantity)
    
    logger.info(f"   → {len(stock)} articles en stock")
    
    return stock


def generate_purchase_suggestions(
    db: Session,
    days_ahead: int = 7,
    store_id: int | None = None,
    safety_margin: float = 1.2
) -> List[Dict]:
    """
    Génère des suggestions de commandes fournisseurs.
    
    Args:
        days_ahead: Nombre de jours à prévoir
        store_id: ID du magasin (None = tous)
        safety_margin: Marge de sécurité (1.2 = +20%)
    
    Returns:
        Liste de suggestions [{ingredient, quantité, fournisseur, urgence}]
    """
    
    logger.info("🤖 Génération suggestions d'achats...")
    logger.info(f"   Paramètres : J+{days_ahead}, marge={safety_margin}")
    
    # 1. Calculer consommation théorique
    consumption = calculate_theoretical_consumption(db, days_ahead, store_id)
    
    # 2. Récupérer stock actuel
    stock = get_current_stock(db, store_id)
    
    # 3. Analyser les écarts et générer suggestions
    suggestions = []
    
    for ingredient_id, needed_quantity in consumption.items():
        ingredient = db.get(Ingredient, ingredient_id)
        if not ingredient:
            continue
        
        current_stock = stock.get(ingredient_id, 0.0)
        
        # Appliquer marge de sécurité
        needed_quantity_safe = needed_quantity * safety_margin
        
        # Calculer pénurie
        shortage = needed_quantity_safe - current_stock
        
        # Si pénurie > 0, générer suggestion
        if shortage > 0:
            # Trouver le fournisseur préféré
            supplier_item = db.scalar(
                select(SupplierItem).where(
                    SupplierItem.ingredient_id == ingredient_id
                ).limit(1)
            )
            
            supplier = None
            unit_price = 0.0
            if supplier_item:
                supplier = db.get(Supplier, supplier_item.supplier_id)
                unit_price = float(supplier_item.unit_price)
            
            # Déterminer l'urgence
            if current_stock < needed_quantity * 0.5:
                urgency = "HIGH"  # Stock < 50% du besoin
            elif current_stock < needed_quantity * 0.8:
                urgency = "MEDIUM"
            else:
                urgency = "LOW"
            
            suggestion = {
                "ingredient_id": ingredient_id,
                "ingredient_name": ingredient.name,
                "unit": ingredient.unit or "unit",
                "current_stock": round(current_stock, 2),
                "needed_quantity": round(needed_quantity, 2),
                "needed_quantity_safe": round(needed_quantity_safe, 2),
                "shortage": round(shortage, 2),
                "to_order": round(shortage, 2),
                "supplier_id": supplier.id if supplier else None,
                "supplier_name": supplier.name if supplier else "Non défini",
                "unit_price": unit_price,
                "estimated_cost": round(shortage * unit_price, 2),
                "urgency": urgency,
                "store_id": store_id
            }
            
            suggestions.append(suggestion)
    
    # Trier par urgence puis par coût
    urgency_order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    suggestions.sort(key=lambda x: (urgency_order[x["urgency"]], -x["estimated_cost"]))
    
    logger.info(f"   ✅ {len(suggestions)} suggestions générées")
    logger.info(f"      - HIGH: {sum(1 for s in suggestions if s['urgency'] == 'HIGH')}")
    logger.info(f"      - MEDIUM: {sum(1 for s in suggestions if s['urgency'] == 'MEDIUM')}")
    logger.info(f"      - LOW: {sum(1 for s in suggestions if s['urgency'] == 'LOW')}")
    
    return suggestions


def display_suggestions(suggestions: List[Dict]) -> None:
    """Affiche les suggestions dans la console."""
    
    print("\n" + "="*80)
    print("📋 SUGGESTIONS D'ACHATS FOURNISSEURS")
    print("="*80 + "\n")
    
    if not suggestions:
        print("✅ Aucun achat nécessaire. Stocks suffisants.")
        return
    
    total_cost = sum(s["estimated_cost"] for s in suggestions)
    
    print(f"Total suggestions : {len(suggestions)}")
    print(f"Coût total estimé : {total_cost:,.2f}€\n")
    
    # Grouper par urgence
    for urgency in ["HIGH", "MEDIUM", "LOW"]:
        urgent_suggestions = [s for s in suggestions if s["urgency"] == urgency]
        
        if not urgent_suggestions:
            continue
        
        urgency_emoji = {"HIGH": "🔴", "MEDIUM": "🟡", "LOW": "🟢"}
        print(f"\n{urgency_emoji[urgency]} Urgence {urgency} ({len(urgent_suggestions)} articles)")
        print("-" * 80)
        
        for s in urgent_suggestions:
            print(f"\n  📦 {s['ingredient_name']}")
            print(f"     Stock actuel : {s['current_stock']:.2f} {s['unit']}")
            print(f"     Besoin J+7   : {s['needed_quantity']:.2f} {s['unit']}")
            print(f"     À commander  : {s['to_order']:.2f} {s['unit']}")
            print(f"     Fournisseur  : {s['supplier_name']}")
            print(f"     Prix unitaire: {s['unit_price']:.2f}€")
            print(f"     Coût estimé  : {s['estimated_cost']:.2f}€")
    
    print("\n" + "="*80 + "\n")


# ============================================================
# Endpoint API (utilisable dans FastAPI)
# ============================================================

def get_purchase_suggestions_api(
    db: Session,
    days_ahead: int = 7,
    store_id: int | None = None,
    safety_margin: float = 1.2
) -> Dict:
    """Version API retournant un dict JSON-friendly."""
    
    suggestions = generate_purchase_suggestions(
        db=db,
        days_ahead=days_ahead,
        store_id=store_id,
        safety_margin=safety_margin
    )
    
    total_cost = sum(s["estimated_cost"] for s in suggestions)
    
    return {
        "generated_at": datetime.now().isoformat(),
        "period": {
            "days_ahead": days_ahead,
            "start_date": datetime.now().date().isoformat(),
            "end_date": (datetime.now().date() + timedelta(days=days_ahead)).isoformat()
        },
        "store_id": store_id,
        "safety_margin": safety_margin,
        "summary": {
            "total_suggestions": len(suggestions),
            "high_urgency": sum(1 for s in suggestions if s["urgency"] == "HIGH"),
            "medium_urgency": sum(1 for s in suggestions if s["urgency"] == "MEDIUM"),
            "low_urgency": sum(1 for s in suggestions if s["urgency"] == "LOW"),
            "total_cost": round(total_cost, 2)
        },
        "suggestions": suggestions
    }


# ============================================================
# CLI
# ============================================================

def main():
    """Point d'entrée CLI."""
    
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Génère des suggestions d'achats fournisseurs basées sur les prévisions"
    )
    parser.add_argument(
        "--days",
        type=int,
        default=7,
        help="Nombre de jours à prévoir (défaut: 7)"
    )
    parser.add_argument(
        "--store-id",
        type=int,
        default=None,
        help="ID du magasin (défaut: tous)"
    )
    parser.add_argument(
        "--margin",
        type=float,
        default=1.2,
        help="Marge de sécurité (défaut: 1.2 = +20%%)"
    )
    
    args = parser.parse_args()
    
    # Connexion DB
    db = SessionLocal()
    
    try:
        suggestions = generate_purchase_suggestions(
            db=db,
            days_ahead=args.days,
            store_id=args.store_id,
            safety_margin=args.margin
        )
        
        display_suggestions(suggestions)
        
    except Exception as e:
        logger.exception(f"❌ Erreur : {e}")
        return 1
    finally:
        db.close()
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
