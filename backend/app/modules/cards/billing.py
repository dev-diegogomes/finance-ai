"""Regras de datas e valores das faturas (sem acesso ao banco)."""

from calendar import monthrange
from datetime import date
from decimal import ROUND_DOWN, Decimal


def on_day(year: int, month: int, day: int) -> date:
    return date(year, month, min(day, monthrange(year, month)[1]))


def add_months(value: date, months: int) -> date:
    year, month = divmod(value.year * 12 + value.month - 1 + months, 12)
    return on_day(year, month + 1, value.day)


def closing_date(month: date, closing_day: int) -> date:
    return on_day(month.year, month.month, closing_day)


def invoice_month(purchase: date, closing_day: int) -> date:
    month = purchase.replace(day=1)
    # Compra no dia do fechamento vai para a próxima fatura.
    if purchase >= closing_date(month, closing_day):
        month = add_months(month, 1)
    return month


def due_date(month: date, closing_day: int, due_day: int) -> date:
    target = month if due_day > closing_day else add_months(month, 1)
    return on_day(target.year, target.month, due_day)


def split(total: Decimal, parts: int) -> list[Decimal]:
    base = (total / parts).quantize(Decimal("0.01"), rounding=ROUND_DOWN)
    return [total - base * (parts - 1)] + [base] * (parts - 1)
