# models/user.py
import sqlalchemy as sa
from db import Base

class User(Base):
    __tablename__ = "users"

    id = sa.Column(sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
                   primary_key=True, autoincrement=True)
    email = sa.Column(sa.String(255), index=True, nullable=False)
    # Ajoute d’autres champs si besoin (name, role, etc.)
