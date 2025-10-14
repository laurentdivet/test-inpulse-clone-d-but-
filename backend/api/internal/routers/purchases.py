from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from db import get_db
from backend.models.forecast_details import ForecastDetail
from backend.models.recipes import Recipe
from backend.models.ingredients import Ingredient
from backend.models.inventory_items import InventoryItem
from backend.models.supplier_items import SupplierItem
from backend.models.menu_item import MenuItem

router = APIRouter(
    prefix="/purchase-reco",
    tags=["Purchase Reco"]
)

@router.get("/calculate-needs")
def calculate_purchase_needs(db: Session = Depends(get_db)):
    """
    Calcule les besoins d'achats à partir :
    - des prévisions de ventes (`forecast_details`)
    - des recettes (`recipes` + `ingredients`)
    - des stocks (`inventory_items`)
    - des fournisseurs (`supplier_items`)

    Retourne une liste détaillée des ingrédients à commander,
    leurs quantités manquantes et leur coût total estimé.
    """
    results = []

    try:
        # === 1️⃣ Charger toutes les prévisions ===
        forecasts = db.query(ForecastDetail).options(joinedload(ForecastDetail.menu_item)).all()
        if not forecasts:
            raise HTTPException(status_code=404, detail="Aucune prévision trouvée")

        for forecast in forecasts:
            menu_item = forecast.menu_item
            forecast_qty = forecast.predicted_quantity or 0

            # === 2️⃣ Trouver les ingrédients liés à la recette ===
            recipe_items = (
                db.query(Recipe, Ingredient)
                .join(Ingredient, Recipe.ingredient_id == Ingredient.id)
                .filter(Recipe.menu_item_id == menu_item.id)
                .all()
            )

            for recipe, ingredient in recipe_items:
                required_qty = (recipe.quantity or 0) * forecast_qty

                # === 3️⃣ Vérifier le stock actuel ===
                stock = (
                    db.query(InventoryItem)
                    .filter(InventoryItem.ingredient_id == ingredient.id)
                    .first()
                )
                current_qty = stock.quantity if stock else 0
                shortage = max(required_qty - current_qty, 0)

                if shortage > 0:
                    # === 4️⃣ Trouver le fournisseur le moins cher ===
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

        return {"purchase_needs": results}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur calcul besoins d’achats : {str(e)}")
