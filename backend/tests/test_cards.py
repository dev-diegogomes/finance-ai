from datetime import date

import pytest

from app.modules.cards import billing


@pytest.mark.parametrize(
    "purchase,closing,expected",
    [
        (date(2026, 1, 9), 10, date(2026, 1, 1)),
        (date(2026, 12, 10), 10, date(2027, 1, 1)),  # dia do fechamento
        (date(2026, 2, 28), 31, date(2026, 3, 1)),  # mês curto
    ],
)
def test_invoice_month(purchase, closing, expected):
    assert billing.invoice_month(purchase, closing) == expected


def test_installments_and_payment(client):
    user = {"name": "Teste", "email": "card@exemplo.com.br", "password": "senha-forte-123"}
    client.post("/api/auth/register", json=user)
    token = client.post("/api/auth/login", json=user).json()["access_token"]
    client.headers["Authorization"] = f"Bearer {token}"
    account = client.post(
        "/api/accounts", json={"name": "Banco", "initial_balance": "500"}
    ).json()["id"]
    card = client.post(
        "/api/cards",
        json={"name": "Cartão", "credit_limit": "1000", "closing_day": 10, "due_day": 17},
    ).json()["id"]
    buy = f"/api/cards/{card}/purchases"

    first = client.post(buy, json={
        "description": "Fone", "amount": "100.00", "date": "2026-01-09", "installments": 3,
    }).json()
    assert [p["amount"] for p in first] == ["33.34", "33.33", "33.33"]
    second = client.post(
        buy, json={"description": "Livro", "amount": "10.00", "date": "2026-01-10"}
    ).json()

    invoices = client.get(f"/api/cards/{card}/invoices").json()
    assert [i["total"] for i in invoices] == ["33.34", "43.33", "33.33"]

    pay = f"/api/invoices/{invoices[0]['id']}/payment"
    assert client.post(pay, json={"account_id": account}).status_code == 204
    assert client.post(pay, json={"account_id": account}).status_code == 409
    assert client.get("/api/balances").json()[0]["balance"] == "466.66"
    assert client.get(f"/api/cards/{card}/limit").json()["available"] == "923.34"
    items = client.get(f"/api/invoices/{invoices[0]['id']}/items").json()
    assert [i["amount"] for i in items] == ["33.34"]
    assert client.delete(f"/api/purchases/{first[1]['id']}").status_code == 409
    assert client.delete(f"/api/purchases/{second[0]['id']}").status_code == 204
    assert client.delete(pay).status_code == 204  # estorno
    assert client.get("/api/balances").json()[0]["balance"] == "500.00"
