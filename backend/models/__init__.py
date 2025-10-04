"""
Centralisation des modèles SQLAlchemy.
Permet à Alembic et Base.metadata de connaître toutes les tables.
⚠️ Important : tous les imports doivent correspondre exactement aux fichiers présents dans /models.
"""

# === Fournisseurs et Achats ===
from .suppliers import Supplier
from .supplier_orders import SupplierOrder
from .supplier_items import SupplierItem
from .purchase import Purchase

# === Produits et Recettes ===
from .ingredients import Ingredient
from .inventory_items import InventoryItem
from .recipes import Recipe
from .recipe_ingredients import RecipeIngredient
from .menu_item import MenuItem

# === Commandes et Ventes ===
from .customer import Customer
from .orders import Order
from .order_items import OrderItem
from .sales import Sale
from .sales_forecast import SalesForecast
from .forecast_details import ForecastDetail

# === Utilisateurs et Pipeline ===
from .user import User
from .pipeline_run import PipelineRun

# ✅ Pas de DashboardSupplier ici — ce fichier n’est pas un modèle ORM,
# il exécute simplement des vues SQL via SQLAlchemy (backend/services/dashboard_suppliers.py).
# L’importer ici provoquerait un circular import.

__all__ = [
    "Supplier",
    "SupplierOrder",
    "SupplierItem",
    "Purchase",
    "Ingredient",
    "InventoryItem",
    "Recipe",
    "RecipeIngredient",
    "MenuItem",
    "Customer",
    "Order",
    "OrderItem",
    "Sale",
    "SalesForecast",
    "ForecastDetail",
    "User",
    "PipelineRun",
]
