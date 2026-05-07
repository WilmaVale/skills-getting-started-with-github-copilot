import pytest
from fastapi.testclient import TestClient
from src.app import app


@pytest.fixture
def client():
    """Fixture to provide a TestClient instance for testing the FastAPI app."""
    return TestClient(app)


def test_get_activities(client):
    """Test GET /activities returns all activities correctly."""
    # Arrange
    expected_activities = [
        "Chess Club", "Programming Class", "Gym Class", "Basketball Team",
        "Swim Club", "Art Club", "Drama Club", "Robotics Club", "Math Olympiad"
    ]

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 9
    assert set(data.keys()) == set(expected_activities)
    for activity_name, activity_data in data.items():
        assert "description" in activity_data
        assert "schedule" in activity_data
        assert "max_participants" in activity_data
        assert "participants" in activity_data
        assert isinstance(activity_data["participants"], list)


def test_signup_successful(client):
    """Test successful signup for an activity."""
    # Arrange
    activity_name = "Chess Club"
    email = "newstudent@mergington.edu"

    # Ensure email is not already signed up
    response = client.get("/activities")
    initial_participants = response.json()[activity_name]["participants"]
    assert email not in initial_participants

    # Act
    response = client.post(f"/activities/{activity_name}/signup?email={email}")

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == f"Signed up {email} for {activity_name}"

    # Verify participant was added
    response = client.get("/activities")
    updated_participants = response.json()[activity_name]["participants"]
    assert email in updated_participants


def test_signup_nonexistent_activity(client):
    """Test signup for a non-existent activity returns 404."""
    # Arrange
    invalid_activity = "NonExistent Club"
    email = "student@mergington.edu"

    # Act
    response = client.post(f"/activities/{invalid_activity}/signup?email={email}")

    # Assert
    assert response.status_code == 404
    data = response.json()
    assert data["detail"] == "Activity not found"


def test_signup_duplicate(client):
    """Test duplicate signup returns 400."""
    # Arrange
    activity_name = "Chess Club"
    email = "michael@mergington.edu"  # Already signed up from initial data

    # Act
    response = client.post(f"/activities/{activity_name}/signup?email={email}")

    # Assert
    assert response.status_code == 400
    data = response.json()
    assert data["detail"] == "Student already signed up for this activity"


def test_remove_participant_successful(client):
    """Test successful removal of a participant."""
    # Arrange
    activity_name = "Chess Club"
    email = "michael@mergington.edu"  # Already signed up

    # Act
    response = client.delete(f"/activities/{activity_name}/participants/{email}")

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == f"Removed {email} from {activity_name}"

    # Verify participant was removed
    response = client.get("/activities")
    updated_participants = response.json()[activity_name]["participants"]
    assert email not in updated_participants


def test_remove_participant_nonexistent_activity(client):
    """Test removal from non-existent activity returns 404."""
    # Arrange
    invalid_activity = "NonExistent Club"
    email = "student@mergington.edu"

    # Act
    response = client.delete(f"/activities/{invalid_activity}/participants/{email}")

    # Assert
    assert response.status_code == 404
    data = response.json()
    assert data["detail"] == "Activity not found"


def test_remove_participant_nonexistent_email(client):
    """Test removal of non-existent participant returns 404."""
    # Arrange
    activity_name = "Chess Club"
    nonexistent_email = "notsignedup@mergington.edu"

    # Act
    response = client.delete(f"/activities/{activity_name}/participants/{nonexistent_email}")

    # Assert
    assert response.status_code == 404
    data = response.json()
    assert data["detail"] == "Participant not found"