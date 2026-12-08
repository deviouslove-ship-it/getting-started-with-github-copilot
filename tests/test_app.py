"""Tests for the Mergington High School activities API."""

import sys
from pathlib import Path
from urllib.parse import quote

# Make the src directory importable so tests can import the FastAPI app.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from fastapi.testclient import TestClient

from app import app, activities

client = TestClient(app)

TEST_EMAIL = "test.student@mergington.edu"


def test_get_activities_returns_all_activities():
    response = client.get("/activities")
    assert response.status_code == 200
    data = response.json()
    assert "Chess Club" in data
    assert "Soccer Team" in data
    assert "Science Club" in data
    for details in data.values():
        assert "description" in details
        assert "schedule" in details
        assert "max_participants" in details
        assert "participants" in details


def test_signup_new_student():
    response = client.post(
        f"/activities/{quote('Chess Club')}/signup",
        params={"email": TEST_EMAIL},
    )
    assert response.status_code == 200
    assert TEST_EMAIL in activities["Chess Club"]["participants"]


def test_signup_duplicate_rejected():
    response = client.post(
        f"/activities/{quote('Chess Club')}/signup",
        params={"email": TEST_EMAIL},
    )
    assert response.status_code == 400
    assert activities["Chess Club"]["participants"].count(TEST_EMAIL) == 1


def test_signup_unknown_activity():
    response = client.post(
        f"/activities/{quote('Unknown Club')}/signup",
        params={"email": "someone@mergington.edu"},
    )
    assert response.status_code == 404


def test_remove_participant():
    response = client.delete(
        f"/activities/{quote('Chess Club')}/participants/{quote(TEST_EMAIL)}"
    )
    assert response.status_code == 200
    assert TEST_EMAIL not in activities["Chess Club"]["participants"]


def test_remove_participant_not_signed_up():
    response = client.delete(
        f"/activities/{quote('Chess Club')}/participants/{quote('nobody@mergington.edu')}"
    )
    assert response.status_code == 404


def test_remove_from_unknown_activity():
    response = client.delete(
        f"/activities/{quote('Unknown Club')}/participants/{quote(TEST_EMAIL)}"
    )
    assert response.status_code == 404
