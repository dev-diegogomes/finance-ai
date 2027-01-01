from datetime import date, datetime, timedelta
from decimal import Decimal

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.modules.auth.dependencies import current_user
from app.modules.cards.billing import add_months
from app.modules.categories.models import Category
from app.modules.transactions.models import Transaction
from app.modules.transactions.service import TIMEZONE, balances
from app.modules.users.models import User

router = APIRouter(prefix="/api/reports", tags=["reports"])
ZERO = Decimal("0.00")


class MonthOut(BaseModel):
    month: date
    income: Decimal
    expense: Decimal


class CategoryTotal(BaseModel):
    name: str
    total: Decimal


class SummaryOut(BaseModel):
    """Com o modelo, valores Decimal saem como texto, sem virar float."""

    income: Decimal
    expense: Decimal
    result: Decimal
    total_balance: Decimal
    months: list[MonthOut]
    categories: list[CategoryTotal]


def summary(session: Session, user_id: int, month: date) -> dict:
    months = [add_months(month, offset) for offset in range(-5, 1)]
    end = add_months(month, 1) - timedelta(days=1)
    rows = session.execute(
        select(Transaction.date, Transaction.kind, Category.name, func.sum(Transaction.amount))
        .outerjoin(Category, Category.id == Transaction.category_id)
        .where(Transaction.user_id == user_id, Transaction.date.between(months[0], end))
        .group_by(Transaction.date, Transaction.kind, Category.name)
    ).all()

    series = {m: {"month": m, "income": ZERO, "expense": ZERO} for m in months}
    categories: dict[str, Decimal] = {}
    for day, kind, category, amount in rows:
        key = day.replace(day=1)
        series[key][kind] += amount
        if key == month and kind == "expense":
            name = category or "Sem categoria"
            categories[name] = categories.get(name, ZERO) + amount

    current = series[month]
    return {
        "income": current["income"],
        "expense": current["expense"],
        "result": current["income"] - current["expense"],
        "total_balance": sum((a["balance"] for a in balances(session, user_id, None)), ZERO),
        "months": list(series.values()),
        "categories": [
            {"name": name, "total": total}
            for name, total in sorted(categories.items(), key=lambda c: c[1], reverse=True)
        ],
    }


@router.get("/summary", response_model=SummaryOut)
def get_summary(
    month: str | None = Query(None, pattern=r"^20\d{2}-(0[1-9]|1[0-2])$"),
    user: User = Depends(current_user),
    session: Session = Depends(get_session),
):
    chosen = f"{month}-01" if month else datetime.now(TIMEZONE).date().replace(day=1).isoformat()
    return summary(session, user.id, date.fromisoformat(chosen))
