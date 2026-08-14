from fastapi.testclient import TestClient


def register_and_login(client: TestClient):
    register_response = client.post(
        "/auth/register",
        json={
            "username": "orderuser",
            "email": "orderuser@example.com",
            "password": "password123",
        },
    )

    assert register_response.status_code == 201

    login_response = client.post(
        "/auth/login",
        json={
            "email": "orderuser@example.com",
            "password": "password123",
        },
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}",
    }


def create_product(client: TestClient, headers):
    category_response = client.post(
        "/categories",
        json={
            "name": "Order Category",
            "description": "Category for order tests",
        },
    )

    assert category_response.status_code in (200, 201)

    category_id = category_response.json()["id"]

    product_response = client.post(
        "/products",
        json={
            "name": "Order Product",
            "description": "Product for order testing",
            "price": 100.0,
            "stock": 10,
            "category_id": category_id,
        },
    )

    assert product_response.status_code in (200, 201)

    product_id = product_response.json()["id"]

    # Product creation no longer automatically creates inventory.
    # Create the inventory explicitly for order tests.
    inventory_response = client.post(
        "/inventory",
        headers=headers,
        json={
            "product_id": product_id,
            "quantity": 10,
        },
    )

    assert inventory_response.status_code == 201

    return product_id


def test_create_order_from_cart(client: TestClient):
    headers = register_and_login(client)

    product_id = create_product(
        client,
        headers,
    )

    cart_response = client.post(
        "/cart/items",
        headers=headers,
        json={
            "product_id": product_id,
            "quantity": 2,
        },
    )

    assert cart_response.status_code == 201

    order_response = client.post(
        "/orders",
        headers=headers,
    )

    assert order_response.status_code == 201

    data = order_response.json()

    assert data["status"] == "pending"
    assert data["total_amount"] == 200.0
    assert len(data["items"]) == 1
    assert data["items"][0]["product_id"] == product_id
    assert data["items"][0]["quantity"] == 2
    assert data["items"][0]["price"] == 100.0


def test_order_clears_cart(client: TestClient):
    headers = register_and_login(client)

    product_id = create_product(
        client,
        headers,
    )

    cart_response = client.post(
        "/cart/items",
        headers=headers,
        json={
            "product_id": product_id,
            "quantity": 1,
        },
    )

    assert cart_response.status_code == 201

    order_response = client.post(
        "/orders",
        headers=headers,
    )

    assert order_response.status_code == 201

    cart_response = client.get(
        "/cart",
        headers=headers,
    )

    assert cart_response.status_code == 200
    assert cart_response.json()["items"] == []
    assert cart_response.json()["total"] == 0.0


def test_order_reduces_inventory(client: TestClient):
    headers = register_and_login(client)

    product_id = create_product(
        client,
        headers,
    )

    cart_response = client.post(
        "/cart/items",
        headers=headers,
        json={
            "product_id": product_id,
            "quantity": 3,
        },
    )

    assert cart_response.status_code == 201

    order_response = client.post(
        "/orders",
        headers=headers,
    )

    assert order_response.status_code == 201

    inventory_response = client.get(
        f"/inventory/{product_id}",
        headers=headers,
    )

    assert inventory_response.status_code == 200

    inventory = inventory_response.json()

    assert inventory["quantity"] == 7


def test_create_order_with_empty_cart_fails(client: TestClient):
    headers = register_and_login(client)

    response = client.post(
        "/orders",
        headers=headers,
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Cart is empty"


def test_insufficient_inventory_fails(client: TestClient):
    headers = register_and_login(client)

    product_id = create_product(
        client,
        headers,
    )

    cart_response = client.post(
        "/cart/items",
        headers=headers,
        json={
            "product_id": product_id,
            "quantity": 10,
        },
    )

    assert cart_response.status_code == 201

    # Manually try to increase cart beyond inventory.
    response = client.post(
        "/cart/items",
        headers=headers,
        json={
            "product_id": product_id,
            "quantity": 1,
        },
    )

    assert response.status_code == 400


def test_get_orders(client: TestClient):
    headers = register_and_login(client)

    response = client.get(
        "/orders",
        headers=headers,
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_order_by_id(client: TestClient):
    headers = register_and_login(client)

    product_id = create_product(
        client,
        headers,
    )

    cart_response = client.post(
        "/cart/items",
        headers=headers,
        json={
            "product_id": product_id,
            "quantity": 1,
        },
    )

    assert cart_response.status_code == 201

    create_response = client.post(
        "/orders",
        headers=headers,
    )

    assert create_response.status_code == 201

    order_id = create_response.json()["id"]

    response = client.get(
        f"/orders/{order_id}",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["id"] == order_id


def test_get_nonexistent_order_fails(client: TestClient):
    headers = register_and_login(client)

    response = client.get(
        "/orders/999999",
        headers=headers,
    )

    assert response.status_code == 404


def test_orders_require_authentication(client: TestClient):
    response = client.get("/orders")

    assert response.status_code == 401


def test_create_order_requires_authentication(client: TestClient):
    response = client.post("/orders")

    assert response.status_code == 401