from sqlalchemy import Column, Integer, String
from db import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)  # longueur ajoutée
    password = Column(String(255), nullable=False)  # longueur ajoutée
    full_name = Column(String(255), nullable=True)  # longueur ajoutée
