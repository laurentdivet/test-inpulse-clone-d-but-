from db import Base, engine
from backend.models import user, supplier, sales, inventory

print("📦 Création des tables…")
Base.metadata.create_all(bind=engine)
print("✅ Tables créées avec succès.")
