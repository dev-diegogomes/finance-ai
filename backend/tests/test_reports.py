def test_monthly_summary(client):
    user = {"name": "Teste", "email": "rel@exemplo.com.br", "password": "senha-forte-123"}
    client.post("/api/auth/register", json=user)
    token = client.post("/api/auth/login", json=user).json()["access_token"]
    client.headers["Authorization"] = f"Bearer {token}"
    account = client.post("/api/accounts", json={"name": "Banco"}).json()["id"]
    for kind, amount, day in (
        ("income", "100.00", "2026-03-05"),
        ("expense", "40.00", "2026-03-31"),
        ("expense", "15.00", "2026-02-28"),
        ("expense", "99.00", "2026-04-01"),  # fora do mês consultado
    ):
        body = {"kind": kind, "description": "Teste", "amount": amount,
                "date": day, "account_id": account}
        assert client.post("/api/transactions", json=body).status_code == 201

    data = client.get("/api/reports/summary?month=2026-03").json()
    assert (data["income"], data["expense"], data["result"]) == ("100.00", "40.00", "60.00")
    assert data["months"][-2]["expense"] == "15.00"
    assert data["categories"] == [{"name": "Sem categoria", "total": "40.00"}]
    assert client.get("/api/reports/summary?month=2026-13").status_code == 422
