from fastapi import APIRouter, Depends, BackgroundTasks, HTTPException
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from datetime import datetime
from db import get_db
from backend.models.forecast_details import ForecastDetail
from backend.models.recipes import Recipe
from backend.models.ingredients import Ingredient
from backend.models.inventory_items import InventoryItem
from backend.models.supplier_items import SupplierItem
from backend.models.menu_item import MenuItem
from services.send_report import send_purchase_reco_report

router = APIRouter(
    prefix="/purchase-reco",
    tags=["Purchase Reco"]
)


# ===============================
# Calcul des besoins d’achat
# ===============================
def calculate_needs_internal(db: Session):
    """
    Calcule les besoins d’achats à partir :
      - des prévisions (`forecast_details`)
      - des recettes (`recipes` + `ingredients`)
      - des stocks (`inventory_items`)
      - des prix fournisseurs (`supplier_items`)
    Retourne une liste de recommandations d’achat.
    """
    results = []

    forecasts = db.query(ForecastDetail).options(joinedload(ForecastDetail.menu_item)).all()
    if not forecasts:
        raise HTTPException(status_code=404, detail="Aucune prévision disponible")

    for forecast in forecasts:
        menu_item = forecast.menu_item
        forecast_qty = forecast.predicted_quantity or 0

        # === Trouver les ingrédients nécessaires ===
        recipe_items = (
            db.query(Recipe, Ingredient)
            .join(Ingredient, Recipe.ingredient_id == Ingredient.id)
            .filter(Recipe.menu_item_id == menu_item.id)
            .all()
        )

        for recipe, ingredient in recipe_items:
            required_qty = (recipe.quantity or 0) * forecast_qty

            # === Stock actuel ===
            stock = (
                db.query(InventoryItem)
                .filter(InventoryItem.ingredient_id == ingredient.id)
                .first()
            )
            current_qty = stock.quantity if stock else 0
            shortage = max(required_qty - current_qty, 0)

            if shortage > 0:
                # === Trouver le meilleur fournisseur ===
                supplier_item = (
                    db.query(SupplierItem)
                    .filter(SupplierItem.ingredient_id == ingredient.id)
                    .order_by(SupplierItem.price.asc())
                    .first()
                )

                results.append({
                    "menu_item": menu_item.name,
                    "ingredient": ingredient.name,
                    "needed_qty": float(required_qty),
                    "in_stock": float(current_qty),
                    "to_buy": float(shortage),
                    "unit": ingredient.unit,
                    "supplier_id": supplier_item.supplier_id if supplier_item else None,
                    "unit_price": float(supplier_item.price) if supplier_item else None,
                    "total_cost": round(shortage * supplier_item.price, 2) if supplier_item else None
                })

    return results


# ===============================
# Route API : /purchase-reco/calculate
# ===============================
@router.get("/calculate")
def calculate_needs(db: Session = Depends(get_db)):
    """
    Retourne les besoins d’achat en temps réel.
    """
    try:
        results = calculate_needs_internal(db)
        return {"purchase_needs": results, "count": len(results)}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur calcul besoins d’achat : {str(e)}")


# ===============================
# Route API : /purchase-reco/run
# ===============================
@router.post("/run")
def run_purchase_reco(background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """
    Lance le calcul complet des besoins d’achat
    puis envoie un rapport (dashboard + mail) en tâche de fond.
    """
    try:
        results = calculate_needs_internal(db)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Envoi du rapport par e-mail (optionnel)
        background_tasks.add_task(send_purchase_reco_report, results, timestamp)

        return {
            "message": f"Recommandation d’achat lancée à {timestamp}",
            "items_to_buy": len(results),
            "status": "processing"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lancement purchase reco : {str(e)}")
