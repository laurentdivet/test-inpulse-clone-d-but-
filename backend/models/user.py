import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from db import Base


class User(Base):
    __tablename__ = "users"

    id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True, autoincrement=True
    )
    email = sa.Column(sa.String(255), unique=True, nullable=False, index=True)
    password_hash = sa.Column(sa.String(255), nullable=False)
    role = sa.Column(sa.String(50), default="user")
