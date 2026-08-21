from fastapi.testclient import TestClient


def register_and_login(
    client: TestClient,
    username: str = "notificationuser",
    email: str = "notificationuser@example.com",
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


def create_notification(
    client: TestClient,
    headers: dict[str, str],
    db,
):
    from models.notification import Notification

    user_id = int(
        client.get(
            "/auth/me",
            headers=headers,
        ).json()["id"]
    )

    notification = Notification(
        user_id=user_id,
        type="order",
        title="Order Created",
        message="Your order has been created successfully.",
    )

    db.add(notification)
    db.commit()
    db.refresh(notification)

    return notification.id


def test_get_notifications_empty(client: TestClient):
    headers = register_and_login(client)

    response = client.get(
        "/notifications",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json() == []


def test_get_notifications(
    client: TestClient,
    db_session,
):
    headers = register_and_login(client)

    notification_id = create_notification(
        client,
        headers,
        db_session,
    )

    response = client.get(
        "/notifications",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["id"] == notification_id
    assert data[0]["type"] == "order"
    assert data[0]["title"] == "Order Created"
    assert data[0]["message"] == (
        "Your order has been created successfully."
    )
    assert data[0]["is_read"] is False


def test_get_notification(
    client: TestClient,
    db_session,
):
    headers = register_and_login(client)

    notification_id = create_notification(
        client,
        headers,
        db_session,
    )

    response = client.get(
        f"/notifications/{notification_id}",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == notification_id
    assert data["type"] == "order"
    assert data["is_read"] is False


def test_get_notification_not_found(client: TestClient):
    headers = register_and_login(client)

    response = client.get(
        "/notifications/999999",
        headers=headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Notification not found"


def test_mark_notification_as_read(
    client: TestClient,
    db_session,
):
    headers = register_and_login(client)

    notification_id = create_notification(
        client,
        headers,
        db_session,
    )

    response = client.patch(
        f"/notifications/{notification_id}/read",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == notification_id
    assert data["is_read"] is True


def test_mark_notification_as_read_not_found(client: TestClient):
    headers = register_and_login(client)

    response = client.patch(
        "/notifications/999999/read",
        headers=headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Notification not found"


def test_mark_all_notifications_as_read(
    client: TestClient,
    db_session,
):
    headers = register_and_login(client)

    notification_id_1 = create_notification(
        client,
        headers,
        db_session,
    )

    from models.notification import Notification

    user_id = int(
        client.get(
            "/auth/me",
            headers=headers,
        ).json()["id"]
    )

    notification_2 = Notification(
        user_id=user_id,
        type="promotion",
        title="Special Offer",
        message="20% off today.",
    )

    db_session.add(notification_2)
    db_session.commit()

    response = client.patch(
        "/notifications/read-all",
        headers=headers,
    )

    assert response.status_code == 204

    response = client.get(
        "/notifications",
        headers=headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 2
    assert all(
        notification["is_read"] is True
        for notification in data
    )


def test_delete_notification(
    client: TestClient,
    db_session,
):
    headers = register_and_login(client)

    notification_id = create_notification(
        client,
        headers,
        db_session,
    )

    response = client.delete(
        f"/notifications/{notification_id}",
        headers=headers,
    )

    assert response.status_code == 204

    response = client.get(
        f"/notifications/{notification_id}",
        headers=headers,
    )

    assert response.status_code == 404


def test_delete_notification_not_found(client: TestClient):
    headers = register_and_login(client)

    response = client.delete(
        "/notifications/999999",
        headers=headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Notification not found"


def test_user_cannot_access_another_users_notification(
    client: TestClient,
    db_session,
):
    headers_user_1 = register_and_login(
        client,
        username="notificationuser1",
        email="notificationuser1@example.com",
    )

    notification_id = create_notification(
        client,
        headers_user_1,
        db_session,
    )

    headers_user_2 = register_and_login(
        client,
        username="notificationuser2",
        email="notificationuser2@example.com",
    )

    response = client.get(
        f"/notifications/{notification_id}",
        headers=headers_user_2,
    )

    assert response.status_code == 404

    response = client.patch(
        f"/notifications/{notification_id}/read",
        headers=headers_user_2,
    )

    assert response.status_code == 404

    response = client.delete(
        f"/notifications/{notification_id}",
        headers=headers_user_2,
    )

    assert response.status_code == 404
