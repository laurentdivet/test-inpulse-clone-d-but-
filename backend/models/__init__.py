from .suppliers import Supplier
from .supplier_orders import SupplierOrder
from .supplier_items import SupplierItem
from .purchase import Purchase
from .inventory import InventoryItem
from .menu_item import MenuItem
from .customer import Customer
from .order_items import OrderItem
from .orders import Order
from .ingredients import Ingredient
from .recipes import Recipe
from .recipe_ingredients import RecipeIngredient   # ✅ ajouté
from .sales import Sale
from .user import User
from .sales_forecast import SalesForecast

# Optionnel : pour éviter les warnings d'import non utilisé
__all__ = [
    "Supplier",
    "SupplierOrder",
    "SupplierItem",
    "Purchase",
    "InventoryItem",
    "MenuItem",
    "Customer",
    "OrderItem",
    "Order",
    "Ingredient",
    "Recipe",
    "RecipeIngredient",   # ✅ ajouté ici aussi
    "Sale",
    "User",
    "SalesForecast",      # ✅ corrigé (classe, pas module)
]
