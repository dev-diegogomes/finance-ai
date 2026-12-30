from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, ForeignKeyConstraint, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base import Base, Owned


class Card(Owned, Base):
    __tablename__ = "cards"
    __table_args__ = (
        UniqueConstraint("id", "user_id"),
        CheckConstraint("closing_day BETWEEN 1 AND 31", name="closing_day"),
        CheckConstraint("due_day BETWEEN 1 AND 31", name="due_day"),
        CheckConstraint("credit_limit >= 0", name="credit_limit"),
    )

    name: Mapped[str] = mapped_column(String(80))
    credit_limit: Mapped[Decimal]
    closing_day: Mapped[int]
    due_day: Mapped[int]


class CardInvoice(Owned, Base):
    __tablename__ = "card_invoices"
    __table_args__ = (
        UniqueConstraint("id", "user_id"),
        UniqueConstraint("card_id", "reference_month"),
        ForeignKeyConstraint(["card_id", "user_id"], ["cards.id", "cards.user_id"]),
        ForeignKeyConstraint(
            ["payment_account_id", "user_id"], ["accounts.id", "accounts.user_id"]
        ),
        CheckConstraint(
            "num_nulls(paid_at, paid_amount, payment_account_id) IN (0, 3)",
            name="payment",
        ),
        CheckConstraint("paid_amount > 0", name="paid_amount"),
    )

    card_id: Mapped[int]
    reference_month: Mapped[date]
    due_date: Mapped[date]
    paid_at: Mapped[datetime | None]
    paid_amount: Mapped[Decimal | None]
    payment_account_id: Mapped[int | None]
