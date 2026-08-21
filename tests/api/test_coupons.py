from datetime import datetime, timedelta, timezone

from tests.conftest import TestingSessionLocal
from models.coupon import Coupon


def get_auth_headers(client):
    response = client.post(
        "/auth/register",
        json={
            "username": "couponuser",
            "email": "coupon@example.com",
            "password": "password123",
        },
    )

    assert response.status_code == 201

    response = client.post(
        "/auth/login",
        json={
            "email": "coupon@example.com",
            "password": "password123",
        },
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}",
    }


def test_create_percentage_coupon(client):
    headers = get_auth_headers(client)

    response = client.post(
        "/coupons",
        json={
            "code": "save20",
            "discount_type": "percentage",
            "discount_value": 20,
        },
        headers=headers,
    )

    assert response.status_code == 201

    data = response.json()

    assert data["code"] == "SAVE20"
    assert data["discount_type"] == "percentage"
    assert data["discount_value"] == 20
    assert data["is_active"] is True
    assert data["usage_limit"] is None
    assert data["usage_count"] == 0


def test_create_fixed_coupon(client):
    headers = get_auth_headers(client)

    response = client.post(
        "/coupons",
        json={
            "code": "save15",
            "discount_type": "fixed",
            "discount_value": 15,
            "usage_limit": 100,
        },
        headers=headers,
    )

    assert response.status_code == 201

    data = response.json()

    assert data["code"] == "SAVE15"
    assert data["discount_type"] == "fixed"
    assert data["discount_value"] == 15
    assert data["usage_limit"] == 100


def test_duplicate_coupon_code(client):
    headers = get_auth_headers(client)

    coupon = {
        "code": "duplicate",
        "discount_type": "percentage",
        "discount_value": 10,
    }

    response = client.post(
        "/coupons",
        json=coupon,
        headers=headers,
    )

    assert response.status_code == 201

    response = client.post(
        "/coupons",
        json=coupon,
        headers=headers,
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Coupon code already exists"


def test_invalid_discount_type(client):
    headers = get_auth_headers(client)

    response = client.post(
        "/coupons",
        json={
            "code": "invalidtype",
            "discount_type": "random",
            "discount_value": 10,
        },
        headers=headers,
    )

    assert response.status_code == 422


def test_percentage_discount_over_100(client):
    headers = get_auth_headers(client)

    response = client.post(
        "/coupons",
        json={
            "code": "over100",
            "discount_type": "percentage",
            "discount_value": 101,
        },
        headers=headers,
    )

    assert response.status_code == 422


def test_negative_discount_value(client):
    headers = get_auth_headers(client)

    response = client.post(
        "/coupons",
        json={
            "code": "negative",
            "discount_type": "fixed",
            "discount_value": -10,
        },
        headers=headers,
    )

    assert response.status_code == 422


def test_invalid_usage_limit(client):
    headers = get_auth_headers(client)

    response = client.post(
        "/coupons",
        json={
            "code": "badlimit",
            "discount_type": "percentage",
            "discount_value": 10,
            "usage_limit": 0,
        },
        headers=headers,
    )

    assert response.status_code == 422


def test_get_coupons(client):
    headers = get_auth_headers(client)

    client.post(
        "/coupons",
        json={
            "code": "first",
            "discount_type": "percentage",
            "discount_value": 10,
        },
        headers=headers,
    )

    client.post(
        "/coupons",
        json={
            "code": "second",
            "discount_type": "fixed",
            "discount_value": 20,
        },
        headers=headers,
    )

    response = client.get(
        "/coupons",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 2


def test_get_coupon(client):
    headers = get_auth_headers(client)

    response = client.post(
        "/coupons",
        json={
            "code": "getme",
            "discount_type": "percentage",
            "discount_value": 25,
        },
        headers=headers,
    )

    coupon_id = response.json()["id"]

    response = client.get(
        f"/coupons/{coupon_id}",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["code"] == "GETME"


def test_get_nonexistent_coupon(client):
    headers = get_auth_headers(client)

    response = client.get(
        "/coupons/999999",
        headers=headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Coupon not found"


def test_update_coupon(client):
    headers = get_auth_headers(client)

    response = client.post(
        "/coupons",
        json={
            "code": "update",
            "discount_type": "percentage",
            "discount_value": 10,
        },
        headers=headers,
    )

    coupon_id = response.json()["id"]

    response = client.patch(
        f"/coupons/{coupon_id}",
        json={
            "discount_value": 25,
            "is_active": False,
        },
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["discount_value"] == 25
    assert data["is_active"] is False


def test_update_nonexistent_coupon(client):
    headers = get_auth_headers(client)

    response = client.patch(
        "/coupons/999999",
        json={
            "discount_value": 25,
        },
        headers=headers,
    )

    assert response.status_code == 404


def test_delete_coupon(client):
    headers = get_auth_headers(client)

    response = client.post(
        "/coupons",
        json={
            "code": "delete",
            "discount_type": "percentage",
            "discount_value": 10,
        },
        headers=headers,
    )

    coupon_id = response.json()["id"]

    response = client.delete(
        f"/coupons/{coupon_id}",
        headers=headers,
    )

    assert response.status_code == 204

    response = client.get(
        f"/coupons/{coupon_id}",
        headers=headers,
    )

    assert response.status_code == 404


def test_delete_nonexistent_coupon(client):
    headers = get_auth_headers(client)

    response = client.delete(
        "/coupons/999999",
        headers=headers,
    )

    assert response.status_code == 404


def test_coupon_requires_authentication(client):
    response = client.get("/coupons")

    assert response.status_code in {401, 403}
