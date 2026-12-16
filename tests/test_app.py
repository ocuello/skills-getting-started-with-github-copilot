import pytest
from fastapi.testclient import TestClient

import src.app as app_module


@pytest.fixture
def client():
    with TestClient(app_module.app) as test_client:
        yield test_client


@pytest.fixture
def isolated_activities(monkeypatch):
    test_activities = {
        "Chess Club": {
            "description": "Learn chess",
            "schedule": "Fridays",
            "max_participants": 4,
            "participants": ["member@example.com"],
        }
    }
    monkeypatch.setattr(app_module, "activities", test_activities)
    return test_activities


def test_root_redirects_to_static_index(client):
    # Organizar
    expected_location = "/static/index.html"

    # Actuar
    response = client.get("/", follow_redirects=False)

    # Afirmar
    assert response.status_code == 307
    assert response.headers["location"] == expected_location


def test_get_activities_returns_activity_data(client, isolated_activities):
    # Organizar
    expected_activities = isolated_activities

    # Actuar
    response = client.get("/activities")

    # Afirmar
    assert response.status_code == 200
    assert response.json() == expected_activities


def test_signup_adds_participant(client, isolated_activities):
    # Organizar
    activity_name = "Chess Club"
    email = "new-member@example.com"

    # Actuar
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Afirmar
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Signed up {email} for {activity_name}"
    }
    assert email in isolated_activities[activity_name]["participants"]


def test_signup_rejects_duplicate_participant(client, isolated_activities):
    # Organizar
    activity_name = "Chess Club"
    email = "member@example.com"

    # Actuar
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Afirmar
    assert response.status_code == 400
    assert response.json() == {
        "detail": "Student is already signed up for this activity"
    }


def test_signup_returns_not_found_for_unknown_activity(client, isolated_activities):
    # Organizar
    activity_name = "Unknown Club"

    # Actuar
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": "new-member@example.com"},
    )

    # Afirmar
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}


def test_remove_participant_removes_existing_member(client, isolated_activities):
    # Organizar
    activity_name = "Chess Club"
    email = "member@example.com"

    # Actuar
    response = client.delete(
        f"/activities/{activity_name}/participants",
        params={"email": email},
    )

    # Afirmar
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Removed {email} from {activity_name}"
    }
    assert email not in isolated_activities[activity_name]["participants"]


def test_remove_participant_returns_not_found_for_unknown_member(
    client, isolated_activities
):
    # Organizar
    activity_name = "Chess Club"
    email = "unknown-member@example.com"

    # Actuar
    response = client.delete(
        f"/activities/{activity_name}/participants",
        params={"email": email},
    )

    # Afirmar
    assert response.status_code == 404
    assert response.json() == {
        "detail": "Student is not signed up for this activity"
    }


def test_remove_participant_returns_not_found_for_unknown_activity(
    client, isolated_activities
):
    # Organizar
    activity_name = "Unknown Club"

    # Actuar
    response = client.delete(
        f"/activities/{activity_name}/participants",
        params={"email": "member@example.com"},
    )

    # Afirmar
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}