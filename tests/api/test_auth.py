def test_register_user(client):
    response = client.post(
        "/auth/register",
        json={
            "username": "testuser",
            "email": "testuser@example.com",
            "password": "Secret123!",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["username"] == "testuser"
    assert data["email"] == "testuser@example.com"
    assert "id" in data
    assert "created_at" in data
    assert "updated_at" in data
    assert "password_hash" not in data


def test_duplicate_email(client):
    user = {
        "username": "user1",
        "email": "duplicate@example.com",
        "password": "Secret123!",
    }

    first_response = client.post(
        "/auth/register",
        json=user,
    )

    assert first_response.status_code == 201

    second_response = client.post(
        "/auth/register",
        json={
            "username": "user2",
            "email": "duplicate@example.com",
            "password": "Secret123!",
        },
    )

    assert second_response.status_code == 400
    assert second_response.json()["detail"] == (
        "Username or email already exists"
    )


def test_duplicate_username(client):
    first_response = client.post(
        "/auth/register",
        json={
            "username": "sameuser",
            "email": "user1@example.com",
            "password": "Secret123!",
        },
    )

    assert first_response.status_code == 201

    second_response = client.post(
        "/auth/register",
        json={
            "username": "sameuser",
            "email": "user2@example.com",
            "password": "Secret123!",
        },
    )

    assert second_response.status_code == 400
    assert second_response.json()["detail"] == (
        "Username or email already exists"
    )


def test_login_success(client):
    client.post(
        "/auth/register",
        json={
            "username": "loginuser",
            "email": "login@example.com",
            "password": "Secret123!",
        },
    )

    response = client.post(
        "/auth/login",
        json={
            "email": "login@example.com",
            "password": "Secret123!",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password(client):
    client.post(
        "/auth/register",
        json={
            "username": "wrongpass",
            "email": "wrongpass@example.com",
            "password": "Secret123!",
        },
    )

    response = client.post(
        "/auth/login",
        json={
            "email": "wrongpass@example.com",
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_login_unknown_user(client):
    response = client.post(
        "/auth/login",
        json={
            "email": "doesnotexist@example.com",
            "password": "Secret123!",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_get_current_user(client):
    client.post(
        "/auth/register",
        json={
            "username": "currentuser",
            "email": "current@example.com",
            "password": "Secret123!",
        },
    )

    login_response = client.post(
        "/auth/login",
        json={
            "email": "current@example.com",
            "password": "Secret123!",
        },
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/auth/me",
        headers={
            "Authorization": f"Bearer {token}",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["username"] == "currentuser"
    assert data["email"] == "current@example.com"
    assert "password_hash" not in data


def test_current_user_without_token(client):
    response = client.get("/auth/me")

    assert response.status_code == 401


def test_current_user_invalid_token(client):
    response = client.get(
        "/auth/me",
        headers={
            "Authorization": "Bearer invalid-token",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid authentication token"