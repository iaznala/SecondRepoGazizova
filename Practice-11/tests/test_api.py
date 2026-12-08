
"""HTTP API tests with monkeypatched repositories (no MongoDB writes)."""

import pytest
from beanie import PydanticObjectId
from fastapi.testclient import TestClient

from app.main import app
from app.models.event import Event
from app.repositories.event_repository import EventRepository
from app.repositories.user_repository import UserRepository


@pytest.fixture
def api(monkeypatch):
    # Тесты используют временное хранилище вместо MongoDB.
    storage = {}
    users = {}

    def as_event(data, event_id=None):
        return Event.model_construct(
            id=event_id or PydanticObjectId(),
            **data
        )

    async def create_event(self, data):
        event = as_event(data.model_dump())
        storage[str(event.id)] = event
        return event

    async def get_events(self):
        return list(storage.values())

    async def get_event(self, event_id):
        return storage.get(str(event_id))

    async def update_event(self, event_id, data):
        current = storage.get(str(event_id))

        if current is None:
            return None

        values = current.model_dump(exclude={"id"})
        values.update(
            data.model_dump(
                exclude_unset=True,
                exclude_none=True
            )
        )

        updated = as_event(values, event_id=current.id)
        storage[str(event_id)] = updated
        return updated

    async def delete_event(self, event_id):
        return storage.pop(str(event_id), None) is not None

    async def user_get(self, email):
        return users.get(email)

    async def user_create(self, email, password_hash):
        user = type(
            "TestUser",
            (),
            {
                "email": email,
                "password_hash": password_hash
            }
        )()

        users[email] = user
        return user

    monkeypatch.setattr(EventRepository, "create", create_event)
    monkeypatch.setattr(EventRepository, "get_all", get_events)
    monkeypatch.setattr(EventRepository, "get", get_event)
    monkeypatch.setattr(EventRepository, "update", update_event)
    monkeypatch.setattr(EventRepository, "delete", delete_event)

    monkeypatch.setattr(UserRepository, "get_by_email", user_get)
    monkeypatch.setattr(UserRepository, "create", user_create)

    return TestClient(app), storage


@pytest.fixture
def event_data():
    return {
        "title": "Сетевые технологии",
        "image": "https://example.com/event.png",
        "description": "Тестирование API",
        "tags": ["FastAPI", "pytest"],
        "location": "Уфа",
    }


def test_get_empty_list(api):
    client, _ = api

    response = client.get("/event/")

    assert response.status_code == 200
    assert response.json() == []


def test_create_event(api, event_data):
    client, _ = api

    response = client.post("/event/new", json=event_data)

    assert response.status_code == 201
    assert response.json()["title"] == event_data["title"]
    assert len(response.json()["_id"]) == 24


def test_get_event_by_id(api, event_data):
    client, _ = api

    created = client.post(
        "/event/new",
        json=event_data
    ).json()

    response = client.get(f"/event/{created['_id']}")

    assert response.status_code == 200
    assert response.json()["location"] == "Уфа"


def test_get_events_after_creation(api, event_data):
    client, _ = api

    client.post("/event/new", json=event_data)
    response = client.get("/event/")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_update_event(api, event_data):
    client, _ = api

    event_id = client.post(
        "/event/new",
        json=event_data
    ).json()["_id"]

    response = client.put(
        f"/event/{event_id}",
        json={"location": "Москва"}
    )

    assert response.status_code == 200
    assert response.json()["location"] == "Москва"

    assert (
        client.get(f"/event/{event_id}").json()["location"]
        == "Москва"
    )


def test_delete_event(api, event_data):
    client, _ = api

    event_id = client.post(
        "/event/new",
        json=event_data
    ).json()["_id"]

    response = client.delete(f"/event/{event_id}")

    assert response.status_code == 200
    assert (
        response.json()["message"]
        == "Event deleted successfully"
    )

    assert client.get("/event/").json() == []


def test_get_missing_event(api):
    client, _ = api

    response = client.get(
        "/event/507f1f77bcf86cd799439011"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"


def test_update_missing_event(api):
    client, _ = api

    response = client.put(
        "/event/507f1f77bcf86cd799439011",
        json={"location": "Москва"}
    )

    assert response.status_code == 404


def test_delete_missing_event(api):
    client, _ = api

    response = client.delete(
        "/event/507f1f77bcf86cd799439011"
    )

    assert response.status_code == 404


def test_invalid_event_id(api):
    client, _ = api

    response = client.get("/event/invalid-id")

    assert response.status_code == 422


def test_invalid_event_payload(api):
    client, _ = api

    response = client.post(
        "/event/new",
        json={"title": "Нет описания"}
    )

    assert response.status_code == 422
    assert "detail" in response.json()


def test_signup(api):
    client, _ = api

    response = client.post(
        "/user/signup",
        json={
            "email": "student@example.com",
            "password": "Test12345"
        }
    )

    assert response.status_code == 200
    assert (
        response.json()["message"]
        == "User successfully registered!"
    )


def test_duplicate_signup(api):
    client, _ = api

    payload = {
        "email": "student@example.com",
        "password": "Test12345"
    }

    assert client.post(
        "/user/signup",
        json=payload
    ).status_code == 200

    response = client.post("/user/signup", json=payload)

    assert response.status_code == 409


def test_signin(api):
    client, _ = api

    payload = {
        "email": "student@example.com",
        "password": "Test12345"
    }

    client.post("/user/signup", json=payload)
    response = client.post("/user/signin", json=payload)

    assert response.status_code == 200
    assert (
        response.json()["message"]
        == "User signed in successfully"
    )


def test_signin_wrong_password(api):
    client, _ = api

    client.post(
        "/user/signup",
        json={
            "email": "student@example.com",
            "password": "Test12345"
        }
    )

    response = client.post(
        "/user/signin",
        json={
            "email": "student@example.com",
            "password": "Wrong12345"
        }
    )

    assert response.status_code == 401


def test_signin_unknown_user(api):
    client, _ = api

    response = client.post(
        "/user/signin",
        json={
            "email": "absent@example.com",
            "password": "Test12345"
        }
    )

    assert response.status_code == 401


def test_short_password_rejected(api):
    client, _ = api

    response = client.post(
        "/user/signup",
        json={
            "email": "student@example.com",
            "password": "short"
        }
    )

    assert response.status_code == 422


def test_invalid_email_rejected(api):
    client, _ = api

    response = client.post(
        "/user/signup",
        json={
            "email": "not-an-email",
            "password": "Test12345"
        }
    )

    assert response.status_code == 422


def test_openapi_contains_api_routes(api):
    client, _ = api

    response = client.get("/openapi.json")

    assert response.status_code == 200

    paths = response.json()["paths"]

    assert "post" in paths["/event/new"]
    assert "get" in paths["/event/"]
    assert "post" in paths["/user/signup"]
    assert "post" in paths["/user/signin"]
