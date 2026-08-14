def test_create_category_and_product_workflow(client):
    # 1. Create a category
    category_response = client.post(
        "/categories/",
        json={"name": "Gaming"},
    )

    assert category_response.status_code == 201

    category = category_response.json()

    assert category["name"] == "Gaming"
    assert "id" in category

    category_id = category["id"]

    # 2. Create a product using that category
    product_response = client.post(
        "/products/",
        json={
            "name": "Gaming Laptop",
            "description": "High-performance gaming laptop",
            "price": 1800.00,
            "stock": 10,
            "category_id": category_id,
        },
    )

    assert product_response.status_code == 201

    product = product_response.json()

    assert product["name"] == "Gaming Laptop"
    assert product["category_id"] == category_id
    assert product["price"] == 1800.00
    assert product["stock"] == 10

    product_id = product["id"]

    # 3. Retrieve the product
    get_response = client.get(
        f"/products/{product_id}"
    )

    assert get_response.status_code == 200

    retrieved_product = get_response.json()

    # 4. Verify the retrieved product
    assert retrieved_product["id"] == product_id
    assert retrieved_product["name"] == "Gaming Laptop"
    assert retrieved_product["category_id"] == category_id