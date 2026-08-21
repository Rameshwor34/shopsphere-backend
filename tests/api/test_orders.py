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
def test_order_with_percentage_coupon(client: TestClient):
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

    assert cart_response.status_code in (200, 201)

    coupon_response = client.post(
        "/coupons",
        json={
            "code": "save20",
            "discount_type": "percentage",
            "discount_value": 20,
        },
        headers=headers,
    )

    assert coupon_response.status_code == 201

    response = client.post(
        "/orders",
        json={
            "coupon_code": "SAVE20",
        },
        headers=headers,
    )

    assert response.status_code == 201

    data = response.json()

    assert data["coupon_code"] == "SAVE20"
    assert data["discount_amount"] == 40.0
    assert data["total_amount"] == 160.0

def test_order_with_fixed_coupon(client: TestClient):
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

    assert cart_response.status_code in (200, 201)

    coupon_response = client.post(
        "/coupons",
        json={
            "code": "SAVE30",
            "discount_type": "fixed",
            "discount_value": 30,
        },
        headers=headers,
    )

    assert coupon_response.status_code == 201

    response = client.post(
        "/orders",
        json={
            "coupon_code": "SAVE30",
        },
        headers=headers,
    )

    assert response.status_code == 201

    data = response.json()

    assert data["coupon_code"] == "SAVE30"
    assert data["discount_amount"] == 30.0
    assert data["total_amount"] == 170.0

def test_order_with_invalid_coupon(client: TestClient):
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

    assert cart_response.status_code in (200, 201)

    response = client.post(
        "/orders",
        json={
            "coupon_code": "DOESNOTEXIST",
        },
        headers=headers,
    )

    assert response.status_code == 400

from datetime import UTC, datetime, timedelta


def test_order_with_inactive_coupon(client: TestClient):
    headers = register_and_login(client)

    product_id = create_product(client, headers)

    client.post(
        "/cart/items",
        headers=headers,
        json={"product_id": product_id, "quantity": 2},
    )

    coupon_response = client.post(
        "/coupons",
        headers=headers,
        json={
            "code": "INACTIVE20",
            "discount_type": "percentage",
            "discount_value": 20,
            "is_active": False,
        },
    )

    assert coupon_response.status_code == 201

    response = client.post(
        "/orders",
        headers=headers,
        json={"coupon_code": "INACTIVE20"},
    )

    assert response.status_code == 400


def test_order_with_expired_coupon(client: TestClient):
    headers = register_and_login(client)

    product_id = create_product(client, headers)

    client.post(
        "/cart/items",
        headers=headers,
        json={"product_id": product_id, "quantity": 2},
    )

    coupon_response = client.post(
        "/coupons",
        headers=headers,
        json={
            "code": "EXPIRED20",
            "discount_type": "percentage",
            "discount_value": 20,
            "expires_at": (
                datetime.now(UTC) - timedelta(days=1)
            ).isoformat(),
        },
    )

    assert coupon_response.status_code == 201

    response = client.post(
        "/orders",
        headers=headers,
        json={"coupon_code": "EXPIRED20"},
    )

    assert response.status_code == 400


def test_coupon_usage_count_increments(client: TestClient):
    headers = register_and_login(client)

    product_id = create_product(client, headers)

    client.post(
        "/cart/items",
        headers=headers,
        json={"product_id": product_id, "quantity": 1},
    )

    coupon_response = client.post(
        "/coupons",
        headers=headers,
        json={
            "code": "ONETIME",
            "discount_type": "percentage",
            "discount_value": 20,
            "usage_limit": 1,
        },
    )

    assert coupon_response.status_code == 201

    coupon_id = coupon_response.json()["id"]

    order_response = client.post(
        "/orders",
        headers=headers,
        json={"coupon_code": "ONETIME"},
    )

    assert order_response.status_code == 201

    coupon_check = client.get(
        f"/coupons/{coupon_id}",
        headers=headers,
    )

    assert coupon_check.status_code == 200
    assert coupon_check.json()["usage_count"] == 1


def test_coupon_usage_limit_reached(client: TestClient):
    headers = register_and_login(client)

    product_id = create_product(client, headers)

    coupon_response = client.post(
        "/coupons",
        headers=headers,
        json={
            "code": "LIMITED",
            "discount_type": "percentage",
            "discount_value": 20,
            "usage_limit": 1,
        },
    )

    assert coupon_response.status_code == 201

    client.post(
        "/cart/items",
        headers=headers,
        json={"product_id": product_id, "quantity": 1},
    )

    first_order = client.post(
        "/orders",
        headers=headers,
        json={"coupon_code": "LIMITED"},
    )

    assert first_order.status_code == 201

    # Add another item for the second order.
    client.post(
        "/cart/items",
        headers=headers,
        json={"product_id": product_id, "quantity": 1},
    )

    second_order = client.post(
        "/orders",
        headers=headers,
        json={"coupon_code": "LIMITED"},
    )

    assert second_order.status_code == 400


def test_fixed_coupon_cannot_make_total_negative(client: TestClient):
    headers = register_and_login(client)

    product_id = create_product(client, headers)

    client.post(
        "/cart/items",
        headers=headers,
        json={"product_id": product_id, "quantity": 1},
    )

    coupon_response = client.post(
        "/coupons",
        headers=headers,
        json={
            "code": "BIGDISCOUNT",
            "discount_type": "fixed",
            "discount_value": 500,
        },
    )

    assert coupon_response.status_code == 201

    response = client.post(
        "/orders",
        headers=headers,
        json={"coupon_code": "BIGDISCOUNT"},
    )

    assert response.status_code == 201

    data = response.json()

    assert data["discount_amount"] == 100.0
    assert data["total_amount"] == 0.0


def test_order_without_coupon(client: TestClient):
    headers = register_and_login(client)

    product_id = create_product(client, headers)

    client.post(
        "/cart/items",
        headers=headers,
        json={"product_id": product_id, "quantity": 2},
    )

    response = client.post(
        "/orders",
        headers=headers,
    )

    assert response.status_code == 201

    data = response.json()

    assert data["coupon_code"] is None
    assert data["discount_amount"] == 0.0
    assert data["total_amount"] == 200.0

