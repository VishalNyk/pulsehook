import uuid

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_email_notification(client: AsyncClient) -> None:
    payload = {
        "channel": "email",
        "recipient_email": "alice@example.com",
        "subject": "Welcome",
        "body": "Hello from PulseHook!",
    }
    response = await client.post("/api/v1/notifications", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["channel"] == "email"
    assert data["recipient_email"] == "alice@example.com"
    assert data["subject"] == "Welcome"
    assert data["body"] == "Hello from PulseHook!"
    assert data["status"] == "pending"
    assert uuid.UUID(data["id"])
    assert "created_at" in data
    assert "updated_at" in data


@pytest.mark.asyncio
async def test_create_sms_notification(client: AsyncClient) -> None:
    payload = {
        "channel": "sms",
        "recipient_phone": "+15551234567",
        "body": "Your OTP is 123456",
    }
    response = await client.post("/api/v1/notifications", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["channel"] == "sms"
    assert data["recipient_phone"] == "+15551234567"
    assert data["status"] == "pending"


@pytest.mark.asyncio
async def test_create_notification_validation_errors(client: AsyncClient) -> None:
    # Email without recipient_email
    res_email = await client.post(
        "/api/v1/notifications",
        json={"channel": "email", "body": "Missing email"},
    )
    assert res_email.status_code == 422

    # SMS without recipient_phone
    res_sms = await client.post(
        "/api/v1/notifications",
        json={"channel": "sms", "body": "Missing phone"},
    )
    assert res_sms.status_code == 422

    # Empty body
    res_empty = await client.post(
        "/api/v1/notifications",
        json={
            "channel": "email",
            "recipient_email": "bob@example.com",
            "body": "",
        },
    )
    assert res_empty.status_code == 422


@pytest.mark.asyncio
async def test_get_notification_by_id_and_not_found(client: AsyncClient) -> None:
    create_res = await client.post(
        "/api/v1/notifications",
        json={
            "channel": "email",
            "recipient_email": "carol@example.com",
            "body": "Test get",
        },
    )
    created_id = create_res.json()["id"]

    get_res = await client.get(f"/api/v1/notifications/{created_id}")
    assert get_res.status_code == 200
    assert get_res.json()["id"] == created_id

    missing_res = await client.get(f"/api/v1/notifications/{uuid.uuid4()}")
    assert missing_res.status_code == 404


@pytest.mark.asyncio
async def test_list_notifications_filtering_and_pagination(
    client: AsyncClient,
) -> None:
    await client.post(
        "/api/v1/notifications",
        json={
            "channel": "email",
            "recipient_email": "one@example.com",
            "body": "Email 1",
        },
    )
    await client.post(
        "/api/v1/notifications",
        json={
            "channel": "sms",
            "recipient_phone": "+15550001111",
            "body": "SMS 1",
        },
    )
    await client.post(
        "/api/v1/notifications",
        json={
            "channel": "email",
            "recipient_email": "two@example.com",
            "body": "Email 2",
        },
    )

    all_res = await client.get("/api/v1/notifications")
    assert all_res.status_code == 200
    assert all_res.json()["total"] == 3
    assert len(all_res.json()["items"]) == 3

    filtered_res = await client.get("/api/v1/notifications?channel=email&limit=1&offset=1")
    assert filtered_res.status_code == 200
    filtered_data = filtered_res.json()
    assert filtered_data["total"] == 2
    assert filtered_data["limit"] == 1
    assert filtered_data["offset"] == 1
    assert len(filtered_data["items"]) == 1
    assert filtered_data["items"][0]["channel"] == "email"
