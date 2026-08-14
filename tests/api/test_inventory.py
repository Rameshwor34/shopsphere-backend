from tests.api.test_cart import register_and_login


def create_product(client, headers):
    category_response = client.post(
        "/categories/",
        json={"name": "Inventory Category"},
        headers=headers,
    )

    category_id = category_response.json()["id"]

    product_response = client.post(
        "/products/",
        json={
            "name": "Inventory Product",
            "description": "Product for inventory testing",
            "price": 100.0,
            "stock": 10,
            "category_id": category_id,
        },
        headers=headers,
    )

    return product_response.json()


def test_create_inventory(client):
    headers = register_and_login(client)

    product = create_product(client, headers)

    response = client.post(
        "/inventory",
        json={
            "product_id": product["id"],
            "quantity": 50,
        },
        headers=headers,
    )

    assert response.status_code == 201

    data = response.json()

    assert data["product_id"] == product["id"]
    assert data["quantity"] == 50
    assert "id" in data
    assert "created_at" in data
    assert "updated_at" in data


def test_get_inventory(client):
    headers = register_and_login(client)

    product = create_product(client, headers)

    client.post(
        "/inventory",
        json={
            "product_id": product["id"],
            "quantity": 25,
        },
        headers=headers,
    )

    response = client.get(
        "/inventory",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) >= 1
    assert any(
        item["product_id"] == product["id"]
        for item in data
    )


def test_get_product_inventory(client):
    headers = register_and_login(client)

    product = create_product(client, headers)

    client.post(
        "/inventory",
        json={
            "product_id": product["id"],
            "quantity": 30,
        },
        headers=headers,
    )

    response = client.get(
        f"/inventory/{product['id']}",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["product_id"] == product["id"]
    assert data["quantity"] == 30


def test_update_inventory(client):
    headers = register_and_login(client)

    product = create_product(client, headers)

    client.post(
        "/inventory",
        json={
            "product_id": product["id"],
            "quantity": 20,
        },
        headers=headers,
    )

    response = client.patch(
        f"/inventory/{product['id']}",
        json={
            "quantity": 75,
        },
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["product_id"] == product["id"]
    assert data["quantity"] == 75


def test_create_inventory_for_nonexistent_product(client):
    headers = register_and_login(client)

    response = client.post(
        "/inventory",
        json={
            "product_id": 999999,
            "quantity": 10,
        },
        headers=headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Product not found"


def test_create_duplicate_inventory(client):
    headers = register_and_login(client)

    product = create_product(client, headers)

    first_response = client.post(
        "/inventory",
        json={
            "product_id": product["id"],
            "quantity": 10,
        },
        headers=headers,
    )

    assert first_response.status_code == 201

    second_response = client.post(
        "/inventory",
        json={
            "product_id": product["id"],
            "quantity": 20,
        },
        headers=headers,
    )

    assert second_response.status_code == 400
    assert (
        second_response.json()["detail"]
        == "Inventory already exists for this product"
    )


def test_get_nonexistent_inventory(client):
    headers = register_and_login(client)

    response = client.get(
        "/inventory/999999",
        headers=headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Inventory not found"


def test_update_nonexistent_inventory(client):
    headers = register_and_login(client)

    response = client.patch(
        "/inventory/999999",
        json={
            "quantity": 50,
        },
        headers=headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Inventory not found"


def test_inventory_negative_quantity(client):
    headers = register_and_login(client)

    product = create_product(client, headers)

    response = client.post(
        "/inventory",
        json={
            "product_id": product["id"],
            "quantity": -10,
        },
        headers=headers,
    )

    assert response.status_code == 422

def test_inventory_updates_product_stock(client):
    headers = register_and_login(client)

    product = create_product(client, headers)

    response = client.post(
        "/inventory",
        json={
            "product_id": product["id"],
            "quantity": 40,
        },
        headers=headers,
    )

    assert response.status_code == 201

    product_response = client.get(
        f"/products/{product['id']}",
        headers=headers,
    )

    assert product_response.status_code == 200

    product_data = product_response.json()

    assert product_data["stock"] == 40

def test_inventory_update_updates_product_stock(client):
    headers = register_and_login(client)

    product = create_product(client, headers)

    client.post(
        "/inventory",
        json={
            "product_id": product["id"],
            "quantity": 20,
        },
        headers=headers,
    )

    response = client.patch(
        f"/inventory/{product['id']}",
        json={
            "quantity": 80,
        },
        headers=headers,
    )

    assert response.status_code == 200

    product_response = client.get(
        f"/products/{product['id']}",
        headers=headers,
    )

    assert product_response.status_code == 200

    product_data = product_response.json()

    assert product_data["stock"] == 80