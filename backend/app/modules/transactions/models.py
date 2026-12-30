import uuid
from datetime import date as Date
from decimal import Decimal

from sqlalchemy import CheckConstraint, ForeignKeyConstraint, Index, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base import Base, Owned


def category_fk() -> ForeignKeyConstraint:
    # Garante que a categoria é do mesmo usuário e do mesmo tipo.
    return ForeignKeyConstraint(
        ["category_id", "user_id", "kind"],
        ["categories.id", "categories.user_id", "categories.kind"],
    )


class Recurrence(Owned, Base):
    __tablename__ = "recurrences"
    __table_args__ = (
        UniqueConstraint("id", "user_id"),
        category_fk(),
        ForeignKeyConstraint(["account_id", "user_id"], ["accounts.id", "accounts.user_id"]),
        ForeignKeyConstraint(["card_id", "user_id"], ["cards.id", "cards.user_id"]),
        CheckConstraint("kind IN ('income', 'expense')", name="kind"),
        CheckConstraint("amount > 0", name="amount"),
        CheckConstraint("num_nonnulls(account_id, card_id) = 1", name="source"),
        CheckConstraint("card_id IS NULL OR kind = 'expense'", name="card_expense"),
        CheckConstraint("day_of_month BETWEEN 1 AND 31", name="day_of_month"),
        CheckConstraint("end_date >= start_date", name="period"),
    )

    kind: Mapped[str] = mapped_column(String(7))
    description: Mapped[str] = mapped_column(String(160))
    amount: Mapped[Decimal]
    day_of_month: Mapped[int]
    start_date: Mapped[Date]
    end_date: Mapped[Date | None]
    category_id: Mapped[int | None]
    account_id: Mapped[int | None]
    card_id: Mapped[int | None]


class Transaction(Owned, Base):
    __tablename__ = "transactions"
    __table_args__ = (
        category_fk(),
        ForeignKeyConstraint(["account_id", "user_id"], ["accounts.id", "accounts.user_id"]),
        ForeignKeyConstraint(
            ["invoice_id", "user_id"], ["card_invoices.id", "card_invoices.user_id"]
        ),
        ForeignKeyConstraint(
            ["recurrence_id", "user_id"], ["recurrences.id", "recurrences.user_id"]
        ),
        UniqueConstraint("recurrence_id", "date"),
        UniqueConstraint("installment_group", "installment_number"),
        CheckConstraint("kind IN ('income', 'expense')", name="kind"),
        CheckConstraint("amount > 0", name="amount"),
        CheckConstraint("num_nonnulls(account_id, invoice_id) = 1", name="source"),
        CheckConstraint("invoice_id IS NULL OR kind = 'expense'", name="card_expense"),
        CheckConstraint(
            "num_nulls(installment_group, installment_number, installment_total) = 3 OR "
            "(num_nulls(installment_group, installment_number, installment_total) = 0 "
            "AND installment_number BETWEEN 1 AND installment_total)",
            name="installment",
        ),
        Index(None, "user_id", "date"),
    )

    kind: Mapped[str] = mapped_column(String(7))
    description: Mapped[str] = mapped_column(String(160))
    amount: Mapped[Decimal]
    date: Mapped[Date]
    category_id: Mapped[int | None]
    account_id: Mapped[int | None]
    invoice_id: Mapped[int | None]
    recurrence_id: Mapped[int | None]
    installment_group: Mapped[uuid.UUID | None]
    installment_number: Mapped[int | None]
    installment_total: Mapped[int | None]


class Transfer(Owned, Base):
    __tablename__ = "transfers"
    __table_args__ = (
        ForeignKeyConstraint(["from_account_id", "user_id"], ["accounts.id", "accounts.user_id"]),
        ForeignKeyConstraint(["to_account_id", "user_id"], ["accounts.id", "accounts.user_id"]),
        CheckConstraint("amount > 0", name="amount"),
        CheckConstraint("from_account_id <> to_account_id", name="accounts"),
    )

    from_account_id: Mapped[int]
    to_account_id: Mapped[int]
    amount: Mapped[Decimal]
    date: Mapped[Date]
