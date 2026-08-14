def register_and_login(client):
    response = client.post(
        "/auth/register",
        json={
            "username": "wishlistuser",
            "email": "wishlistuser@example.com",
            "password": "password123",
        },
    )

    assert response.status_code in [201, 400]

    response = client.post(
        "/auth/login",
        json={
            "email": "wishlistuser@example.com",
            "password": "password123",
        },
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}"
    }


def create_product(client, stock=10, price=100.0):
    category_response = client.post(
        "/categories/",
        json={
            "name": "Wishlist Category",
        },
    )

    assert category_response.status_code == 201

    category_id = category_response.json()["id"]

    response = client.post(
        "/products/",
        json={
            "name": "Wishlist Product",
            "description": "Test wishlist product",
            "price": price,
            "stock": stock,
            "category_id": category_id,
        },
    )

    assert response.status_code == 201

    return response.json()


def test_get_empty_wishlist(client):
    headers = register_and_login(client)

    response = client.get(
        "/wishlist",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["items"] == []
    assert "id" in data
    assert "user_id" in data
    assert "created_at" in data
    assert "updated_at" in data


def test_get_existing_wishlist(client):
    headers = register_and_login(client)
    product = create_product(client)

    response = client.post(
        "/wishlist/items",
        json={
            "product_id": product["id"],
        },
        headers=headers,
    )

    assert response.status_code == 201

    response = client.get(
        "/wishlist",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data["items"]) == 1
    assert data["items"][0]["product_id"] == product["id"]


def test_add_product_to_wishlist(client):
    headers = register_and_login(client)
    product = create_product(client)

    response = client.post(
        "/wishlist/items",
        json={
            "product_id": product["id"],
        },
        headers=headers,
    )

    assert response.status_code == 201

    data = response.json()

    assert len(data["items"]) == 1
    assert data["items"][0]["product_id"] == product["id"]


def test_add_nonexistent_product_to_wishlist(client):
    headers = register_and_login(client)

    response = client.post(
        "/wishlist/items",
        json={
            "product_id": 999999,
        },
        headers=headers,
    )

    assert response.status_code == 404

    assert response.json()["detail"] == "Product not found"


def test_add_duplicate_product_to_wishlist(client):
    headers = register_and_login(client)
    product = create_product(client)

    response = client.post(
        "/wishlist/items",
        json={
            "product_id": product["id"],
        },
        headers=headers,
    )

    assert response.status_code == 201

    response = client.post(
        "/wishlist/items",
        json={
            "product_id": product["id"],
        },
        headers=headers,
    )

    assert response.status_code == 409

    assert (
        response.json()["detail"]
        == "Product already exists in wishlist"
    )


def test_remove_from_wishlist(client):
    headers = register_and_login(client)
    product = create_product(client)

    response = client.post(
        "/wishlist/items",
        json={
            "product_id": product["id"],
        },
        headers=headers,
    )

    assert response.status_code == 201

    response = client.delete(
        f"/wishlist/items/{product['id']}",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["items"] == []


def test_remove_nonexistent_wishlist_item(client):
    headers = register_and_login(client)

    response = client.delete(
        "/wishlist/items/999999",
        headers=headers,
    )

    assert response.status_code == 404

    assert (
        response.json()["detail"]
        == "Wishlist item not found"
    )