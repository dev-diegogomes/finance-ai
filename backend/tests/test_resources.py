from datetime import date

from app.models import Transaction, User


def login(client, email: str) -> dict[str, str]:
    data = {"name": "Teste", "email": email, "password": "senha-forte-123"}
    client.post("/api/auth/register", json=data)
    token = client.post("/api/auth/login", json=data).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_account_crud(client):
    me = login(client, "crud@exemplo.com.br")
    created = client.post("/api/accounts", json={"name": "Banco"}, headers=me)
    assert created.status_code == 201
    url = f"/api/accounts/{created.json()['id']}"
    changed = {"name": "Carteira", "initial_balance": "50.25"}
    assert client.put(url, json=changed, headers=me).json()["initial_balance"] == "50.25"
    assert client.delete(url, headers=me).status_code == 204
    assert client.get("/api/accounts", headers=me).json() == []


def test_users_are_isolated(client):
    assert client.get("/api/accounts").status_code == 401
    me = login(client, "a@exemplo.com.br")
    other = login(client, "b@exemplo.com.br")
    item = client.post("/api/accounts", json={"name": "Minha"}, headers=me).json()
    url = f"/api/accounts/{item['id']}"
    assert client.get("/api/accounts", headers=other).json() == []
    assert client.put(url, json={"name": "Invasor"}, headers=other).status_code == 404
    assert client.delete(url, headers=other).status_code == 404


def test_category_rules(client):
    me = login(client, "cat@exemplo.com.br")
    food = {"name": "Alimentação", "kind": "expense"}
    assert client.post("/api/categories", json=food, headers=me).status_code == 201
    assert client.post("/api/categories", json=food, headers=me).status_code == 409
    for invalid in ({"name": "  ", "kind": "expense"}, {"name": "X", "kind": "other"}):
        assert client.post("/api/categories", json=invalid, headers=me).status_code == 422


def test_cannot_delete_in_use(client, db):
    me = login(client, "uso@exemplo.com.br")
    account = client.post("/api/accounts", json={"name": "Banco"}, headers=me).json()
    category = client.post(
        "/api/categories", json={"name": "Lazer", "kind": "expense"}, headers=me
    ).json()
    user = db.query(User).filter_by(email="uso@exemplo.com.br").one()
    db.add(
        Transaction(
            user_id=user.id, account_id=account["id"], category_id=category["id"],
            kind="expense", description="Cinema", amount=30, date=date(2026, 1, 1),
        )
    )
    db.commit()
    for url in (f"/api/accounts/{account['id']}", f"/api/categories/{category['id']}"):
        assert client.delete(url, headers=me).status_code == 409
