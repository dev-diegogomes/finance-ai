"""Importa todos os modelos para o Alembic enxergá-los."""

from app.core.base import Base
from app.modules.accounts.models import Account
from app.modules.cards.models import Card, CardInvoice
from app.modules.categories.models import Category
from app.modules.transactions.models import Recurrence, Transaction, Transfer
from app.modules.users.models import User

__all__ = [
    "Account", "Base", "Card", "CardInvoice", "Category",
    "Recurrence", "Transaction", "Transfer", "User",
]
