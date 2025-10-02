import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv

# Charger les variables d'environnement depuis .env
load_dotenv()

DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "inpulse")

# Chaîne de connexion SQLAlchemy
SQLALCHEMY_DATABASE_URL = (
    f"mysql+mysqlconnector://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

# Création de l'engine et de la session
engine = create_engine(SQLALCHEMY_DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base pour les modèles SQLAlchemy
Base = declarative_base()

# Dépendance pour FastAPI (à utiliser dans les routes)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- Import des modèles pour qu'ils soient bien enregistrés dans Base.metadata ---
from models.suppliers import Supplier
from models.supplier_orders import SupplierOrder
from models.supplier_items import SupplierItem   # ✅ ajouté
from models.purchase import Purchase
from models.inventory import InventoryItem
from models.menu_item import MenuItem
from models.customer import Customer
from models.order_items import OrderItem
from models.orders import Order
from models.ingredients import Ingredient
from models.recipes import Recipe
# from models.sales import Sale  # à activer si tu veux la table sales
