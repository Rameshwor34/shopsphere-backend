def register_and_login(client):
    response = client.post(
        "/auth/register",
        json={
            "username": "cartuser",
            "email": "cartuser@example.com",
            "password": "password123",
        },
    )

    assert response.status_code in [201, 409]

    response = client.post(
        "/auth/login",
        json={
            "email": "cartuser@example.com",
            "password": "password123",
        },
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}",
    }


def create_product(client, stock=10, price=100.0):
    category_response = client.post(
        "/categories/",
        json={"name": "Cart Category"},
    )

    assert category_response.status_code in [201, 409]

    if category_response.status_code == 201:
        category_id = category_response.json()["id"]
    else:
        categories = client.get("/categories/")
        category_id = categories.json()[0]["id"]

    response = client.post(
        "/products/",
        json={
            "name": "Cart Product",
            "description": "Product for cart testing",
            "price": price,
            "stock": stock,
            "category_id": category_id,
        },
    )

    assert response.status_code == 201

    return response.json()


def test_get_empty_cart(client):
    headers = register_and_login(client)

    response = client.get(
        "/cart",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["items"] == []
    assert data["total"] == 0.0


def test_add_product_to_cart(client):
    headers = register_and_login(client)
    product = create_product(client, stock=10, price=100.0)

    response = client.post(
        "/cart/items",
        json={
            "product_id": product["id"],
            "quantity": 2,
        },
        headers=headers,
    )

    assert response.status_code == 201

    data = response.json()

    assert len(data["items"]) == 1
    assert data["items"][0]["product_id"] == product["id"]
    assert data["items"][0]["quantity"] == 2
    assert data["total"] == 200.0


def test_add_nonexistent_product_to_cart(client):
    headers = register_and_login(client)

    response = client.post(
        "/cart/items",
        json={
            "product_id": 999999,
            "quantity": 1,
        },
        headers=headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Product not found"


def test_add_quantity_exceeding_stock(client):
    headers = register_and_login(client)
    product = create_product(client, stock=5)

    response = client.post(
        "/cart/items",
        json={
            "product_id": product["id"],
            "quantity": 6,
        },
        headers=headers,
    )

    assert response.status_code == 400
    assert (
        response.json()["detail"]
        == "Requested quantity exceeds available stock"
    )


def test_add_same_product_twice(client):
    headers = register_and_login(client)
    product = create_product(client, stock=10, price=50.0)

    response = client.post(
        "/cart/items",
        json={
            "product_id": product["id"],
            "quantity": 2,
        },
        headers=headers,
    )

    assert response.status_code == 201

    response = client.post(
        "/cart/items",
        json={
            "product_id": product["id"],
            "quantity": 3,
        },
        headers=headers,
    )

    assert response.status_code == 201

    data = response.json()

    assert len(data["items"]) == 1
    assert data["items"][0]["quantity"] == 5
    assert data["total"] == 250.0


def test_add_same_product_exceeding_stock(client):
    headers = register_and_login(client)
    product = create_product(client, stock=5)

    response = client.post(
        "/cart/items",
        json={
            "product_id": product["id"],
            "quantity": 4,
        },
        headers=headers,
    )

    assert response.status_code == 201

    response = client.post(
        "/cart/items",
        json={
            "product_id": product["id"],
            "quantity": 2,
        },
        headers=headers,
    )

    assert response.status_code == 400
    assert (
        response.json()["detail"]
        == "Requested quantity exceeds available stock"
    )


def test_update_cart_item(client):
    headers = register_and_login(client)
    product = create_product(client, stock=10, price=100.0)

    client.post(
        "/cart/items",
        json={
            "product_id": product["id"],
            "quantity": 2,
        },
        headers=headers,
    )

    response = client.patch(
        f"/cart/items/{product['id']}",
        json={"quantity": 5},
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["items"][0]["quantity"] == 5
    assert data["total"] == 500.0


def test_update_nonexistent_cart_item(client):
    headers = register_and_login(client)

    response = client.patch(
        "/cart/items/999999",
        json={"quantity": 2},
        headers=headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Cart item not found"


def test_update_quantity_exceeding_stock(client):
    headers = register_and_login(client)
    product = create_product(client, stock=5)

    client.post(
        "/cart/items",
        json={
            "product_id": product["id"],
            "quantity": 2,
        },
        headers=headers,
    )

    response = client.patch(
        f"/cart/items/{product['id']}",
        json={"quantity": 6},
        headers=headers,
    )

    assert response.status_code == 400
    assert (
        response.json()["detail"]
        == "Requested quantity exceeds available stock"
    )


def test_remove_from_cart(client):
    headers = register_and_login(client)
    product = create_product(client, stock=10)

    client.post(
        "/cart/items",
        json={
            "product_id": product["id"],
            "quantity": 2,
        },
        headers=headers,
    )

    response = client.delete(
        f"/cart/items/{product['id']}",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["items"] == []
    assert data["total"] == 0.0


def test_remove_nonexistent_cart_item(client):
    headers = register_and_login(client)

    response = client.delete(
        "/cart/items/999999",
        headers=headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Cart item not found"


def test_clear_cart(client):
    headers = register_and_login(client)
    product = create_product(client, stock=10, price=75.0)

    client.post(
        "/cart/items",
        json={
            "product_id": product["id"],
            "quantity": 2,
        },
        headers=headers,
    )

    response = client.delete(
        "/cart",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["items"] == []
    assert data["total"] == 0.0