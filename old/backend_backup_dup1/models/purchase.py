from sqlalchemy import Column, BigInteger, Float, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from database import Base

class Purchase(Base):
    __tablename__ = "purchases"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    supplier_id = Column(BigInteger, ForeignKey("suppliers.id"), nullable=False)
    amount = Column(Float, nullable=False)  # montant de l’achat
    created_at = Column(DateTime, nullable=True)  # optionnel : date d'achat

    # Relations
    supplier = relationship("Supplier", back_populates="purchases")
