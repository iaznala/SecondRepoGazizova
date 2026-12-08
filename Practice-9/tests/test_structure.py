
from app.main import app
from app.schemas.event import EventCreate, EventUpdate
from app.services.user_service import hash_password, verify_password


def test_routers_are_connected():
    paths = app.openapi()["paths"]

    expected = [
        ("get", "/event/"),
        ("get", "/event/{id}"),
        ("post", "/event/new"),
        ("put", "/event/{id}"),
        ("delete", "/event/{id}"),
        ("post", "/user/signup"),
        ("post", "/user/signin"),
    ]

    for method, path in expected:
        assert path in paths
        assert method in paths[path]


def test_event_schema():
    event = EventCreate(
        title="Test",
        image="https://example.com/a.png",
        description="Hello",
        location="Ufa"
    )

    assert event.tags == []
    assert EventUpdate(
        location="Moscow"
    ).model_dump(exclude_unset=True) == {"location": "Moscow"}


def test_password_hashing():
    encoded = hash_password("Test12345")

    assert "Test12345" not in encoded
    assert verify_password("Test12345", encoded)
    assert not verify_password("Wrong12345", encoded)
