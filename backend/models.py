from sqlalchemy import (
    Column, String, Integer, Float, DateTime, Date, ForeignKey,
    Enum, BigInteger, Text, UniqueConstraint
)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()

# ======================================================
# Core Tables
# ======================================================

class Customer(Base):
    __tablename__ = "customers"
    id = Column(BigInteger(unsigned=True), primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=True)
    phone = Column(String(50), nullable=True)


class Supplier(Base):
    __tablename__ = "suppliers"
    id = Column(BigInteger(unsigned=True), primary_key=True, autoincrement=True)
    name = Column(String(255), unique=True, nullable=False)
    email = Column(String(255), nullable=True)
    phone = Column(String(50), nullable=True)


class Ingredient(Base):
    __tablename__ = "ingredients"
    id = Column(BigInteger(unsigned=True), primary_key=True, autoincrement=True)
    name = Column(String(255), unique=True, nullable=False)
    cost = Column(Float, default=0)
    unit = Column(String(50), default="g")
    quantity = Column(Float, default=0)
    supplier_id = Column(BigInteger(unsigned=True), ForeignKey("suppliers.id"))


class Recipe(Base):
    __tablename__ = "recipes"
    id = Column(BigInteger(unsigned=True), primary_key=True, autoincrement=True)
    name = Column(String(255), unique=True, nullable=False)


class MenuItem(Base):
    __tablename__ = "menu_items"
    id = Column(BigInteger(unsigned=True), primary_key=True, autoincrement=True)
    name = Column(String(255), unique=True, nullable=False)
    category = Column(String(100))
    selling_price = Column(Float, nullable=False)
    recipe_id = Column(BigInteger(unsigned=True), ForeignKey("recipes.id"))


class Order(Base):
    __tablename__ = "orders"
    id = Column(BigInteger(unsigned=True), primary_key=True, autoincrement=True)
    customer_id = Column(BigInteger(unsigned=True), ForeignKey("customers.id"))
    total_amount = Column(Float, nullable=False)
    status = Column(Enum("pending", "completed", "cancelled"), default="pending")
    created_at = Column(DateTime, server_default=func.current_timestamp())


class OrderItem(Base):
    __tablename__ = "order_items"
    id = Column(BigInteger(unsigned=True), primary_key=True, autoincrement=True)
    order_id = Column(BigInteger(unsigned=True), ForeignKey("orders.id"))
    menu_item_id = Column(BigInteger(unsigned=True), ForeignKey("menu_items.id"))
    quantity = Column(Integer, default=1)
    price = Column(Float, nullable=False)


class Purchase(Base):
    __tablename__ = "purchases"
    id = Column(BigInteger(unsigned=True), primary_key=True, autoincrement=True)
    supplier_id = Column(BigInteger(unsigned=True), ForeignKey("suppliers.id"))
    total_amount = Column(Float, nullable=False)
    created_at = Column(DateTime, server_default=func.current_timestamp())


class SupplierOrder(Base):
    __tablename__ = "supplier_orders"
    id = Column(BigInteger(unsigned=True), primary_key=True, autoincrement=True)
    supplier_id = Column(BigInteger(unsigned=True), ForeignKey("suppliers.id"))
    total_amount = Column(Float, nullable=False)
    order_date = Column(DateTime, server_default=func.current_timestamp())
    created_at = Column(DateTime, server_default=func.current_timestamp())
    status = Column(Enum("pending", "sent", "received"), default="pending")


class SupplierItem(Base):
    __tablename__ = "supplier_items"
    id = Column(BigInteger(unsigned=True), primary_key=True, autoincrement=True)
    supplier_id = Column(BigInteger(unsigned=True), ForeignKey("suppliers.id"))
    inventory_item_id = Column(BigInteger(unsigned=True), ForeignKey("inventory_items.id"))


class InventoryItem(Base):
    __tablename__ = "inventory_items"
    id = Column(BigInteger(unsigned=True), primary_key=True, autoincrement=True)
    name = Column(String(255), unique=True, nullable=False)
    ean = Column(String(50), unique=True, nullable=True)


class RecipeIngredient(Base):
    __tablename__ = "recipe_ingredients"
    id = Column(BigInteger(unsigned=True), primary_key=True, autoincrement=True)
    recipe_id = Column(BigInteger(unsigned=True), ForeignKey("recipes.id"))
    ingredient_id = Column(BigInteger(unsigned=True), ForeignKey("ingredients.id"))
    quantity = Column(Float, default=0)


class Sale(Base):
    __tablename__ = "sales"
    id = Column(BigInteger(unsigned=True), primary_key=True, autoincrement=True)
    order_id = Column(BigInteger(unsigned=True), ForeignKey("orders.id"))
    total = Column(Float, nullable=False)


class SalesForecast(Base):
    __tablename__ = "sales_forecasts"
    id = Column(BigInteger(unsigned=True), primary_key=True, autoincrement=True)
    date = Column(Date, nullable=False)
    predicted_sales = Column(Float, nullable=False)
    horizon = Column(Integer, default=7)
    created_at = Column(DateTime, server_default=func.current_timestamp())
    menu_item_id = Column(BigInteger(unsigned=True), ForeignKey("menu_items.id"))


class User(Base):
    __tablename__ = "users"
    id = Column(BigInteger(unsigned=True), primary_key=True, autoincrement=True)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
