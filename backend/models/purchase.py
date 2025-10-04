# models/purchase.py
import sqlalchemy as sa
from sqlalchemy.orm import relationship
from db import Base

class Purchase(Base):
    """
    Respecte la table actuelle:
    - id BIGINT UNSIGNED PK
    - supplier_id BIGINT UNSIGNED FK → suppliers.id
    - purchase_date DATETIME NOT NULL
    - amount FLOAT NOT NULL
    """
    __tablename__ = "purchases"

    id = sa.Column(sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
                   primary_key=True, autoincrement=True)
    supplier_id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        sa.ForeignKey("suppliers.id"),
        index=True,
        nullable=True,
    )
    purchase_date = sa.Column(sa.DateTime, nullable=False)
    amount = sa.Column(sa.Float, nullable=False)

    # Compatibilité code: expose une propriété total_amount (alias de amount)
    @property
    def total_amount(self) -> float:
        return float(self.amount or 0)

    supplier = relationship("Supplier", back_populates="purchases")
