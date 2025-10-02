from sqlalchemy import Column, String, Float, BigInteger, ForeignKey
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

# === Fournisseurs ===
class Supplier(Base):
    __tablename__ = "suppliers"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    name = Column(String(255), unique=True, nullable=False)  # 🔒 Unique
    email = Column(String(255), nullable=False)
    phone = Column(String(50), nullable=True)

    purchases = relationship("Purchase", back_populates="supplier")

# === Clients ===
class Customer(Base):
    __tablename__ = "customers"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False)  # 🔒 Unique

# === Articles/Menu ===
class MenuItem(Base):
    __tablename__ = "menu_items"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    name = Column(String(255), unique=True, nullable=False)  # 🔒 Unique
    category = Column(String(100), nullable=False)
    selling_price = Column(Float, nullable=False)

# === Inventaire ===
class InventoryItem(Base):
    __tablename__ = "inventory_items"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    ean = Column(String(20), unique=True, nullable=False)  # 🔒 Unique
    unit = Column(String(20), nullable=False)
    unit_price = Column(Float, nullable=False)

# === Achats ===
class Purchase(Base):
    __tablename__ = "purchases"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    supplier_id = Column(BigInteger, ForeignKey("suppliers.id"), nullable=False)
    amount = Column(Float, nullable=False)

    supplier = relationship("Supplier", back_populates="purchases")
