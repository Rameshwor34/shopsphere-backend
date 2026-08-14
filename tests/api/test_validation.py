def test_register_invalid_email(client):
    response = client.post(
        "/auth/register",
        json={
            "username": "invalidemailuser",
            "email": "not-an-email",
            "password": "password123",
        },
    )

    assert response.status_code == 422


def test_login_invalid_email(client):
    response = client.post(
        "/auth/login",
        json={
            "email": "not-an-email",
            "password": "password123",
        },
    )

    assert response.status_code == 422


def test_register_missing_username(client):
    response = client.post(
        "/auth/register",
        json={
            "email": "missingusername@example.com",
            "password": "password123",
        },
    )

    assert response.status_code == 422


def test_register_missing_password(client):
    response = client.post(
        "/auth/register",
        json={
            "username": "missingpassword",
            "email": "missingpassword@example.com",
        },
    )

    assert response.status_code == 422


def test_create_product_missing_name(client):
    category_response = client.post(
        "/categories/",
        json={"name": "Validation Category"},
    )

    assert category_response.status_code == 201

    category_id = category_response.json()["id"]

    response = client.post(
        "/products/",
        json={
            "description": "Product without a name",
            "price": 100.00,
            "stock": 5,
            "category_id": category_id,
        },
    )

    assert response.status_code == 422