def test_create_product(client):
    category_response = client.post(
        "/categories/",
        json={"name": "Electronics"},
    )

    assert category_response.status_code == 201

    category_id = category_response.json()["id"]

    response = client.post(
        "/products/",
        json={
            "name": "Laptop",
            "description": "Gaming laptop",
            "price": 1500.00,
            "stock": 10,
            "category_id": category_id,
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "Laptop"
    assert data["description"] == "Gaming laptop"
    assert data["price"] == 1500.00
    assert data["stock"] == 10
    assert data["category_id"] == category_id
    assert "id" in data
    assert "created_at" in data
    assert "updated_at" in data


def test_create_product_category_not_found(client):
    response = client.post(
        "/products/",
        json={
            "name": "Laptop",
            "description": "Gaming laptop",
            "price": 1500.00,
            "stock": 10,
            "category_id": 99999,
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Category not found"


def test_get_products(client):
    category_response = client.post(
        "/categories/",
        json={"name": "Books"},
    )

    category_id = category_response.json()["id"]

    client.post(
        "/products/",
        json={
            "name": "Python Book",
            "description": "Learn Python",
            "price": 50.00,
            "stock": 20,
            "category_id": category_id,
        },
    )

    response = client.get("/products/")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["name"] == "Python Book"
    assert data[0]["category_id"] == category_id


def test_get_product(client):
    category_response = client.post(
        "/categories/",
        json={"name": "Phones"},
    )

    category_id = category_response.json()["id"]

    product_response = client.post(
        "/products/",
        json={
            "name": "iPhone",
            "description": "Smartphone",
            "price": 999.99,
            "stock": 5,
            "category_id": category_id,
        },
    )

    product_id = product_response.json()["id"]

    response = client.get(f"/products/{product_id}")

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == product_id
    assert data["name"] == "iPhone"
    assert data["price"] == 999.99


def test_get_product_not_found(client):
    response = client.get("/products/99999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Product not found"