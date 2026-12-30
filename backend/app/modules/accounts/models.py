from decimal import Decimal

from sqlalchemy import String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base import Base, Owned


class Account(Owned, Base):
    __tablename__ = "accounts"
    __table_args__ = (UniqueConstraint("id", "user_id"),)

    name: Mapped[str] = mapped_column(String(80))
    initial_balance: Mapped[Decimal] = mapped_column(server_default="0")
