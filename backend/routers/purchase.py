from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import ForecastSale, Recipe, Ingredient, Inventory, SupplierItem

router = APIRouter()

@router.get("/calculate-needs")
def calculate_needs(db: Session = Depends(get_db)):
    """
    Calcule les besoins d'achats en fonction des prévisions, recettes et inventaire.
    """
    results = []

    # 1. Charger toutes les prévisions
    forecasts = db.query(ForecastSale).all()

    for forecast in forecasts:
        menu_item = forecast.menu_item
        forecast_qty = forecast.forecast_quantity

        # 2. Trouver les ingrédients de la recette
        recipe_items = (
            db.query(Recipe, Ingredient)
            .join(Ingredient, Recipe.ingredient_id == Ingredient.id)
            .filter(Recipe.menu_item == menu_item)
            .all()
        )

        for recipe, ingredient in recipe_items:
            required_qty = recipe.quantity * forecast_qty

            # 3. Vérifier stock existant
            stock = (
                db.query(Inventory)
                .filter(Inventory.ingredient_id == ingredient.id)
                .first()
            )
            current_qty = stock.quantity if stock else 0
            shortage = required_qty - current_qty

            if shortage > 0:
                # 4. Trouver le fournisseur associé
                supplier_item = (
                    db.query(SupplierItem)
                    .filter(SupplierItem.name == ingredient.name)
                    .first()
                )

                results.append({
                    "menu_item": menu_item,
                    "ingredient": ingredient.name,
                    "needed": required_qty,
                    "in_stock": current_qty,
                    "to_buy": shortage,
                    "unit": ingredient.unit,
                    "supplier": supplier_item.supplier_id if supplier_item else None,
                    "unit_price": supplier_item.unit_price if supplier_item else None,
                    "total_cost": (supplier_item.unit_price * shortage) if supplier_item else None
                })

    return {"purchase_needs": results}
