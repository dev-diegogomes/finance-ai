import pytest


def login(client, email: str) -> dict[str, str]:
    data = {"name": "Teste", "email": email, "password": "senha-forte-123"}
    client.post("/api/auth/register", json=data)
    token = client.post("/api/auth/login", json=data).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def account(client, headers, name: str, initial: str = "0") -> int:
    body = {"name": name, "initial_balance": initial}
    return client.post("/api/accounts", json=body, headers=headers).json()["id"]


@pytest.fixture
def setup(client):
    me = login(client, "mov@exemplo.com.br")
    return me, account(client, me, "Banco", "100.00"), account(client, me, "Carteira")


def entry(account_id: int, kind: str, amount: str, day: str = "2026-01-10") -> dict:
    return {
        "kind": kind, "description": "Teste", "amount": amount,
        "date": day, "account_id": account_id,
    }


def test_balances(client, setup):
    me, bank, wallet = setup
    for body in (
        entry(bank, "income", "50.10"),
        entry(bank, "expense", "20.05"),
        entry(bank, "income", "999.00", "2026-03-01"),  # futuro, fora do saldo
    ):
        assert client.post("/api/transactions", json=body, headers=me).status_code == 201
    move = {"from_account_id": bank, "to_account_id": wallet,
            "amount": "30.00", "date": "2026-01-11"}
    assert client.post("/api/transfers", json=move, headers=me).status_code == 201
    result = client.get("/api/balances?until=2026-01-31", headers=me).json()
    assert {r["name"]: r["balance"] for r in result} == {
        "Banco": "100.05", "Carteira": "30.00",
    }


def test_invalid_data(client, setup):
    me, bank, _ = setup
    category = client.post(
        "/api/categories", json={"name": "Salário", "kind": "income"}, headers=me
    ).json()["id"]
    wrong_kind = {**entry(bank, "expense", "10"), "category_id": category}
    same = {"from_account_id": bank, "to_account_id": bank,
            "amount": "1", "date": "2026-01-01"}
    for url, body in (
        ("/api/transactions", wrong_kind),
        ("/api/transactions", entry(bank, "expense", "-5")),
        ("/api/transfers", same),
    ):
        assert client.post(url, json=body, headers=me).status_code == 422


def test_other_user_cannot_access(client, setup):
    me, bank, _ = setup
    item = client.post(
        "/api/transactions", json=entry(bank, "expense", "5"), headers=me
    ).json()["id"]
    other = login(client, "outro@exemplo.com.br")
    body = entry(bank, "expense", "5")
    assert client.post("/api/transactions", json=body, headers=other).status_code == 404
    assert client.delete(f"/api/transactions/{item}", headers=other).status_code == 404
    assert client.get("/api/transactions", headers=other).json() == []
