# db.py
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

# --- Configuration DB ---
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "inpulse")

SQLALCHEMY_DATABASE_URL = (
    f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

# --- Initialisation SQLAlchemy ---
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=3600,   # recycle les connexions trop vieilles
    echo=False           # mettre True pour debug SQL
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# --- Dépendance pour FastAPI ---
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- Import des modèles (important pour Alembic et Base.metadata) ---
from models.suppliers import Supplier
from models.supplier_orders import SupplierOrder
from models.supplier_items import SupplierItem
from models.purchase import Purchase
from models.inventory import InventoryItem
from models.menu_item import MenuItem
from models.customer import Customer
from models.order_items import OrderItem
from models.orders import Order
from models.ingredients import Ingredient
from models.recipes import Recipe
from models.recipe_ingredients import RecipeIngredient
from models.sales import Sale
from models.sales_forecasts import SalesForecast
from models.user import User
