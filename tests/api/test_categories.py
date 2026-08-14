def test_create_category(client):
    response = client.post(
        "/categories/",
        json={
            "name": "Electronics",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "Electronics"
    assert "id" in data
    assert "created_at" in data
    assert "updated_at" in data


def test_duplicate_category(client):
    client.post(
        "/categories/",
        json={
            "name": "Electronics",
        },
    )

    response = client.post(
        "/categories/",
        json={
            "name": "Electronics",
        },
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Category already exists"


def test_get_categories(client):
    client.post(
        "/categories/",
        json={
            "name": "Electronics",
        },
    )

    client.post(
        "/categories/",
        json={
            "name": "Books",
        },
    )

    response = client.get("/categories/")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 2
    assert data[0]["name"] == "Electronics"
    assert data[1]["name"] == "Books"


def test_get_category(client):
    create_response = client.post(
        "/categories/",
        json={
            "name": "Electronics",
        },
    )

    category_id = create_response.json()["id"]

    response = client.get(f"/categories/{category_id}")

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == category_id
    assert data["name"] == "Electronics"


def test_get_category_not_found(client):
    response = client.get("/categories/9999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Category not found"