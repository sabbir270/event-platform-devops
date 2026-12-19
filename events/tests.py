from datetime import timedelta

import pytest
from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from .models import Event


@pytest.fixture
def user(db):
    return User.objects.create_user("alice", password="secret-pass-123")


@pytest.fixture
def auth_client(user):
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Token {Token.objects.create(user=user).key}")
    return client


@pytest.fixture
def event(user):
    return Event.objects.create(title="DevOps Meetup", location="Bamberg", capacity=1,
                                starts_at=timezone.now() + timedelta(days=7), organizer=user)


def test_health(client):
    assert client.get("/health/").json() == {"status": "ok"}


def test_anyone_can_list_events(db, event):
    response = APIClient().get("/api/events/")
    assert response.status_code == 200
    assert response.json()["results"][0]["title"] == "DevOps Meetup"


def test_search_filters_events(db, event):
    assert APIClient().get("/api/events/?search=bamberg").json()["count"] == 1
    assert APIClient().get("/api/events/?search=munich").json()["count"] == 0


def test_create_requires_login(db):
    assert APIClient().post("/api/events/", {}).status_code == 401


def test_logged_in_user_creates_event(auth_client):
    data = {"title": "Cloud Day", "location": "Remote", "starts_at": "2027-01-15T10:00:00Z", "capacity": 10}
    response = auth_client.post("/api/events/", data)
    assert response.status_code == 201
    assert response.json()["organizer"] == "alice"


def test_register_and_full_event(auth_client, event):
    assert auth_client.post(f"/api/events/{event.id}/register/").status_code == 201
    # capacity is 1, so a second registration is refused
    assert auth_client.post(f"/api/events/{event.id}/register/").status_code == 409


def test_only_organizer_can_delete(db, event):
    other = User.objects.create_user("bob", password="secret-pass-123")
    client = APIClient()
    client.force_authenticate(other)
    assert client.delete(f"/api/events/{event.id}/").status_code == 403
