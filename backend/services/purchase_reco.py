# services/purchase_reco.py
from sqlalchemy.orm import Session
from datetime import date, timedelta
from backend.models.orders import SupplierOrder, SupplierOrderItem
from backend.models.forecast import Forecast
from backend.models.inventory import Inventory
from backend.models.suppliers import SupplierItem

def calculate_needs(db: Session, period: int = 7):
    """
    Calcule les besoins d'achats à partir des prévisions et du stock.
    Crée automatiquement des SupplierOrder et SupplierOrderItem en 'draft'.
    """
    # Charger prévisions et stock
    forecasts = db.query(Forecast).filter(Forecast.period == period).all()
    inventory = {inv.ingredient_id: inv.quantity for inv in db.query(Inventory).all()}
    
    recommendations = {}

    for f in forecasts:
        stock_dispo = inventory.get(f.ingredient_id, 0)
        besoin = f.forecast_qty - stock_dispo

        if besoin > 0:
            supplier_item = (
                db.query(SupplierItem)
                .filter(SupplierItem.ingredient_id == f.ingredient_id)
                .order_by(SupplierItem.unit_price.asc())
                .first()
            )

            if supplier_item:
                supplier_id = supplier_item.supplier_id
                if supplier_id not in recommendations:
                    recommendations[supplier_id] = []

                recommendations[supplier_id].append({
                    "ingredient_id": f.ingredient_id,
                    "qty": besoin,
                    "unit_price": supplier_item.unit_price
                })

    # Créer les bons de commande
    for supplier_id, items in recommendations.items():
        order = SupplierOrder(
            supplier_id=supplier_id,
            expected_delivery_date=date.today() + timedelta(days=2),
            status="draft"
        )
        db.add(order)
        db.flush()

        for item in items:
            db.add(SupplierOrderItem(
                order_id=order.id,
                item_id=item["ingredient_id"],
                quantity=item["qty"],
                unit_price=item["unit_price"]
            ))

    db.commit()
    return recommendations
