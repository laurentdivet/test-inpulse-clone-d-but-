from db import engine
from models.base import Base
from models.user import User
from models.sales import SalesFact
from models.supplier import Supplier

print("📦 Création des tables…")
Base.metadata.create_all(bind=engine)
print("✅ Tables créées avec succès.")
