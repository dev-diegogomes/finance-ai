USER = {"name": "Teste", "email": "auth.teste@exemplo.com.br", "password": "senha-forte-123"}


def sign_in(client) -> str:
    assert client.post("/api/auth/register", json=USER).status_code == 201
    response = client.post("/api/auth/login", json=USER)
    assert response.status_code == 200
    return response.json()["access_token"]


def test_register_login_and_me(client):
    headers = {"Authorization": f"Bearer {sign_in(client)}"}
    response = client.get("/api/users/me", headers=headers)
    assert response.json()["email"] == USER["email"]
    assert "password_hash" not in response.json()


def test_duplicate_email_and_wrong_password(client):
    sign_in(client)
    assert client.post("/api/auth/register", json=USER).status_code == 409
    wrong = {**USER, "password": "errada-123"}
    assert client.post("/api/auth/login", json=wrong).status_code == 401


def test_requires_token(client):
    assert client.get("/api/users/me").status_code == 401
    bad = {"Authorization": "Bearer invalido"}
    assert client.get("/api/users/me", headers=bad).status_code == 401


def test_refresh_rotation_and_reuse(client):
    sign_in(client)
    old = client.cookies["refresh_token"]
    assert client.post("/api/auth/refresh").status_code == 200
    new = client.cookies["refresh_token"]
    assert new != old
    for token in (old, new):  # reutilizar o antigo derruba também o novo
        client.cookies.clear()
        client.cookies.set("refresh_token", token)
        assert client.post("/api/auth/refresh").status_code == 401
