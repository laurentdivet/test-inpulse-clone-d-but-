# models/sales.py
import sqlalchemy as sa
from sqlalchemy.orm import relationship
from db import Base

class Sale(Base):
    __tablename__ = "sales"

    id = sa.Column(sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
                   primary_key=True, autoincrement=True)
    order_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("orders.id"),
        index=True,
        nullable=False,
    )
    # (Le schéma actuel ne contient pas menu_item_id ; on reste minimal)
    order = relationship("Order", back_populates="sales")
