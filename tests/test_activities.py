"""
FastAPI test suite using AAA (Arrange-Act-Assert) pattern.
Tests cover activity listing, signup, email validation, and duplicate prevention.
"""


def test_get_activities_returns_activity_listing(client):
    """
    Test: GET /activities returns full activity list
    
    Arrange: Test client is ready
    Act: Send GET request to /activities
    Assert: Status is 200, response contains activities
    """
    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, dict)
    assert "Chess Club" in data
    assert "Programming Class" in data
    assert data["Chess Club"]["description"] == "Learn strategies and compete in chess tournaments"


def test_signup_for_activity_success(client):
    """
    Test: Valid email signup adds participant and returns success message
    
    Arrange: Client ready with valid email
    Act: POST to /activities/{activity}/signup with valid email
    Assert: Status 200, success message returned, participant added to list
    """
    # Arrange
    email = "newstudent@mergington.edu"
    activity = "Chess Club"

    # Act
    response = client.post(
        f"/activities/{activity}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for {activity}"}
    
    # Verify participant was added
    activities_response = client.get("/activities")
    assert email in activities_response.json()["Chess Club"]["participants"]


def test_signup_for_activity_invalid_email_returns_422(client):
    """
    Test: Invalid email format returns 422 validation error
    
    Arrange: Client ready with invalid email format
    Act: POST to /activities/{activity}/signup with invalid email
    Assert: Status 422, detail contains validation error
    """
    # Arrange
    invalid_email = "not-an-email"
    activity = "Chess Club"

    # Act
    response = client.post(
        f"/activities/{activity}/signup",
        params={"email": invalid_email},
    )

    # Assert
    assert response.status_code == 422
    data = response.json()
    assert "detail" in data
    assert isinstance(data["detail"], list)
    assert len(data["detail"]) > 0
    assert "value_error" in data["detail"][0]["type"].lower()


def test_duplicate_signup_returns_400(client):
    """
    Test: Duplicate signup for same activity returns 400 error
    
    Arrange: Client ready with existing participant email
    Act: POST to /activities/{activity}/signup with duplicate email
    Assert: Status 400, error message about already signed up
    """
    # Arrange
    email = "michael@mergington.edu"  # Already in Chess Club
    activity = "Chess Club"

    # Act
    response = client.post(
        f"/activities/{activity}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"


def test_remove_participant_success(client):
    """
    Test: Remove participant from activity succeeds
    
    Arrange: Client ready with valid email to remove
    Act: DELETE /activities/{activity}/participants with valid email
    Assert: Status 200, success message, participant removed from list
    """
    # Arrange
    email = "michael@mergington.edu"
    activity = "Chess Club"

    # Act
    response = client.delete(
        f"/activities/{activity}/participants",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json()["message"] == f"Removed {email} from {activity}"
    
    # Verify participant was removed
    activities_response = client.get("/activities")
    assert email not in activities_response.json()["Chess Club"]["participants"]


def test_remove_participant_not_found_returns_404(client):
    """
    Test: Remove non-existent participant returns 404
    
    Arrange: Client ready with email not in activity
    Act: DELETE /activities/{activity}/participants with non-participant email
    Assert: Status 404, error message about participant not found
    """
    # Arrange
    email = "nonexistent@mergington.edu"
    activity = "Chess Club"

    # Act
    response = client.delete(
        f"/activities/{activity}/participants",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Participant not found"
