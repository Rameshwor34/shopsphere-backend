from fastapi.testclient import TestClient


def register_and_login(
    client: TestClient,
    username: str = "reviewuser",
    email: str = "reviewuser@example.com",
):
    register_response = client.post(
        "/auth/register",
        json={
            "username": username,
            "email": email,
            "password": "password123",
        },
    )

    assert register_response.status_code == 201

    login_response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": "password123",
        },
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}",
    }


def create_product(client: TestClient):
    category_response = client.post(
        "/categories",
        json={
            "name": "Review Category",
            "description": "Category for review tests",
        },
    )

    assert category_response.status_code in (200, 201)

    category_id = category_response.json()["id"]

    product_response = client.post(
        "/products",
        json={
            "name": "Review Product",
            "description": "Product for review testing",
            "price": 100.0,
            "stock": 10,
            "category_id": category_id,
        },
    )

    assert product_response.status_code in (200, 201)

    return product_response.json()["id"]


def test_create_review(client: TestClient):
    headers = register_and_login(client)
    product_id = create_product(client)

    response = client.post(
        "/reviews",
        headers=headers,
        json={
            "product_id": product_id,
            "rating": 5,
            "comment": "Excellent product!",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["product_id"] == product_id
    assert data["rating"] == 5
    assert data["comment"] == "Excellent product!"
    assert "id" in data
    assert "user_id" in data
    assert "created_at" in data
    assert "updated_at" in data


def test_get_product_reviews(client: TestClient):
    headers = register_and_login(client)
    product_id = create_product(client)

    create_response = client.post(
        "/reviews",
        headers=headers,
        json={
            "product_id": product_id,
            "rating": 4,
            "comment": "Good product",
        },
    )

    assert create_response.status_code == 201

    response = client.get(f"/reviews/product/{product_id}")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["product_id"] == product_id
    assert data[0]["rating"] == 4
    assert data[0]["comment"] == "Good product"


def test_get_reviews_for_nonexistent_product(client: TestClient):
    response = client.get("/reviews/product/999999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Product not found"


def test_create_review_for_nonexistent_product(client: TestClient):
    headers = register_and_login(client)

    response = client.post(
        "/reviews",
        headers=headers,
        json={
            "product_id": 999999,
            "rating": 5,
            "comment": "Does not exist",
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Product not found"


def test_create_review_requires_authentication(client: TestClient):
    product_id = create_product(client)

    response = client.post(
        "/reviews",
        json={
            "product_id": product_id,
            "rating": 5,
            "comment": "Unauthenticated",
        },
    )

    assert response.status_code == 401


def test_invalid_rating_below_one(client: TestClient):
    headers = register_and_login(client)
    product_id = create_product(client)

    response = client.post(
        "/reviews",
        headers=headers,
        json={
            "product_id": product_id,
            "rating": 0,
            "comment": "Invalid rating",
        },
    )

    assert response.status_code == 422


def test_invalid_rating_above_five(client: TestClient):
    headers = register_and_login(client)
    product_id = create_product(client)

    response = client.post(
        "/reviews",
        headers=headers,
        json={
            "product_id": product_id,
            "rating": 6,
            "comment": "Invalid rating",
        },
    )

    assert response.status_code == 422


def test_duplicate_review_is_rejected(client: TestClient):
    headers = register_and_login(client)
    product_id = create_product(client)

    first_response = client.post(
        "/reviews",
        headers=headers,
        json={
            "product_id": product_id,
            "rating": 5,
            "comment": "First review",
        },
    )

    assert first_response.status_code == 201

    second_response = client.post(
        "/reviews",
        headers=headers,
        json={
            "product_id": product_id,
            "rating": 4,
            "comment": "Second review",
        },
    )

    assert second_response.status_code == 400
    assert (
        second_response.json()["detail"]
        == "You have already reviewed this product"
    )


def test_different_users_can_review_same_product(client: TestClient):
    headers_one = register_and_login(
        client,
        username="reviewuser1",
        email="reviewuser1@example.com",
    )

    product_id = create_product(client)

    first_response = client.post(
        "/reviews",
        headers=headers_one,
        json={
            "product_id": product_id,
            "rating": 5,
            "comment": "Excellent",
        },
    )

    assert first_response.status_code == 201

    headers_two = register_and_login(
        client,
        username="reviewuser2",
        email="reviewuser2@example.com",
    )

    second_response = client.post(
        "/reviews",
        headers=headers_two,
        json={
            "product_id": product_id,
            "rating": 4,
            "comment": "Very good",
        },
    )

    assert second_response.status_code == 201

    response = client.get(f"/reviews/product/{product_id}")

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_update_own_review(client: TestClient):
    headers = register_and_login(client)
    product_id = create_product(client)

    create_response = client.post(
        "/reviews",
        headers=headers,
        json={
            "product_id": product_id,
            "rating": 3,
            "comment": "Average",
        },
    )

    assert create_response.status_code == 201

    review_id = create_response.json()["id"]

    response = client.patch(
        f"/reviews/{review_id}",
        headers=headers,
        json={
            "rating": 5,
            "comment": "Actually excellent!",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == review_id
    assert data["rating"] == 5
    assert data["comment"] == "Actually excellent!"


def test_update_nonexistent_review(client: TestClient):
    headers = register_and_login(client)

    response = client.patch(
        "/reviews/999999",
        headers=headers,
        json={
            "rating": 5,
            "comment": "Does not exist",
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Review not found"


def test_user_cannot_update_another_users_review(client: TestClient):
    owner_headers = register_and_login(
        client,
        username="owner",
        email="owner@example.com",
    )

    product_id = create_product(client)

    create_response = client.post(
        "/reviews",
        headers=owner_headers,
        json={
            "product_id": product_id,
            "rating": 5,
            "comment": "Owner review",
        },
    )

    assert create_response.status_code == 201

    review_id = create_response.json()["id"]

    other_headers = register_and_login(
        client,
        username="otheruser",
        email="otheruser@example.com",
    )

    response = client.patch(
        f"/reviews/{review_id}",
        headers=other_headers,
        json={
            "rating": 1,
            "comment": "Hijacked review",
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Review not found"


def test_delete_own_review(client: TestClient):
    headers = register_and_login(client)
    product_id = create_product(client)

    create_response = client.post(
        "/reviews",
        headers=headers,
        json={
            "product_id": product_id,
            "rating": 5,
            "comment": "Delete me",
        },
    )

    assert create_response.status_code == 201

    review_id = create_response.json()["id"]

    delete_response = client.delete(
        f"/reviews/{review_id}",
        headers=headers,
    )

    assert delete_response.status_code == 204

    reviews_response = client.get(f"/reviews/product/{product_id}")

    assert reviews_response.status_code == 200
    assert reviews_response.json() == []


def test_delete_nonexistent_review(client: TestClient):
    headers = register_and_login(client)

    response = client.delete(
        "/reviews/999999",
        headers=headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Review not found"


def test_user_cannot_delete_another_users_review(client: TestClient):
    owner_headers = register_and_login(
        client,
        username="deleteowner",
        email="deleteowner@example.com",
    )

    product_id = create_product(client)

    create_response = client.post(
        "/reviews",
        headers=owner_headers,
        json={
            "product_id": product_id,
            "rating": 5,
            "comment": "Owner review",
        },
    )

    assert create_response.status_code == 201

    review_id = create_response.json()["id"]

    other_headers = register_and_login(
        client,
        username="deleter",
        email="deleter@example.com",
    )

    response = client.delete(
        f"/reviews/{review_id}",
        headers=other_headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Review not found"


def test_update_review_requires_authentication(client: TestClient):
    response = client.patch(
        "/reviews/999999",
        json={"rating": 5},
    )

    assert response.status_code == 401


def test_delete_review_requires_authentication(client: TestClient):
    response = client.delete("/reviews/999999")

    assert response.status_code == 401