"""Tests for activity endpoints using AAA (Arrange-Act-Assert) pattern."""


class TestGetActivities:
    """Tests for GET /activities endpoint."""

    def test_get_activities_returns_all_activities(self, client):
        """Test that get activities returns all activities.
        
        ARRANGE: No setup needed (fixture provides default activities)
        ACT: Make GET request to /activities
        ASSERT: Verify all activities are returned
        """
        # ACT
        response = client.get("/activities")
        
        # ASSERT
        assert response.status_code == 200
        activities = response.json()
        assert len(activities) >= 3
        assert "Chess Club" in activities
        assert "Programming Class" in activities
        assert "Gym Class" in activities

    def test_get_activities_returns_correct_structure(self, client):
        """Test that activity objects have correct structure.
        
        ARRANGE: No setup needed
        ACT: Get activities from endpoint
        ASSERT: Verify each activity has required fields
        """
        # ACT
        response = client.get("/activities")
        activities = response.json()
        
        # ASSERT
        assert response.status_code == 200
        for name, details in activities.items():
            assert "description" in details
            assert "schedule" in details
            assert "max_participants" in details
            assert "participants" in details
            assert isinstance(details["participants"], list)

    def test_get_activities_includes_participants(self, client):
        """Test that activities include current participants.
        
        ARRANGE: No setup needed
        ACT: Get activities
        ASSERT: Verify participants are present
        """
        # ACT
        response = client.get("/activities")
        activities = response.json()
        
        # ASSERT
        chess_club = activities["Chess Club"]
        assert len(chess_club["participants"]) == 2
        assert "michael@mergington.edu" in chess_club["participants"]
        assert "daniel@mergington.edu" in chess_club["participants"]


class TestSignupActivity:
    """Tests for POST /activities/{activity_name}/signup endpoint."""

    def test_signup_valid_student_succeeds(self, client):
        """Test that valid signup adds student to activity.
        
        ARRANGE: Select new student and activity
        ACT: Send signup request
        ASSERT: Verify 200 response and success message
        """
        # ARRANGE
        email = "newstudent@mergington.edu"
        activity_name = "Chess Club"
        
        # ACT
        response = client.post(
            f"/activities/{activity_name}/signup?email={email}",
            params={"email": email}
        )
        
        # ASSERT
        assert response.status_code == 200
        assert "Signed up" in response.json()["message"]
        assert email in response.json()["message"]

    def test_signup_adds_participant_to_list(self, client):
        """Test that signup actually adds participant to activity.
        
        ARRANGE: Prepare new email and activity name
        ACT: Sign up student, then fetch activities
        ASSERT: Verify participant is in the list
        """
        # ARRANGE
        email = "newstudent@mergington.edu"
        activity_name = "Programming Class"
        
        # ACT
        signup_response = client.post(
            f"/activities/{activity_name}/signup?email={email}",
            params={"email": email}
        )
        activities_response = client.get("/activities")
        
        # ASSERT
        assert signup_response.status_code == 200
        activities = activities_response.json()
        assert email in activities[activity_name]["participants"]

    def test_signup_duplicate_fails(self, client):
        """Test that duplicate signup returns 400 error.
        
        ARRANGE: Use student already in activity
        ACT: Attempt to sign up twice
        ASSERT: Verify 400 status and error message
        """
        # ARRANGE
        email = "michael@mergington.edu"  # Already in Chess Club
        activity_name = "Chess Club"
        
        # ACT
        response = client.post(
            f"/activities/{activity_name}/signup?email={email}",
            params={"email": email}
        )
        
        # ASSERT
        assert response.status_code == 400
        assert "already signed up" in response.json()["detail"].lower()

    def test_signup_invalid_activity_fails(self, client):
        """Test that signup to nonexistent activity returns 404.
        
        ARRANGE: Select fake activity name
        ACT: Attempt signup with invalid activity
        ASSERT: Verify 404 status
        """
        # ARRANGE
        email = "student@mergington.edu"
        activity_name = "Fake Activity That Does Not Exist"
        
        # ACT
        response = client.post(
            f"/activities/{activity_name}/signup?email={email}",
            params={"email": email}
        )
        
        # ASSERT
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_signup_full_activity_fails(self, client):
        """Test that signup to full activity returns 400.
        
        ARRANGE: Fill an activity to capacity, then try to add one more
        ACT: Add students until full, then attempt one more
        ASSERT: Verify full activity rejection
        """
        # ARRANGE: Create an activity with low capacity
        activity_name = "Gym Class"  # max_participants: 30, currently has 2
        emails = [f"student{i}@mergington.edu" for i in range(28)]
        
        # ACT: Fill up the activity
        for email in emails:
            client.post(
                f"/activities/{activity_name}/signup?email={email}",
                params={"email": email}
            )
        
        # Now try to add one more (should fail)
        overflow_email = "overflow@mergington.edu"
        response = client.post(
            f"/activities/{activity_name}/signup?email={overflow_email}",
            params={"email": overflow_email}
        )
        
        # ASSERT
        assert response.status_code == 400
        assert "full" in response.json()["detail"].lower()


class TestUnregisterActivity:
    """Tests for DELETE /activities/{activity_name}/unregister endpoint."""

    def test_unregister_valid_student_succeeds(self, client):
        """Test that valid unregister removes student from activity.
        
        ARRANGE: Select student in activity
        ACT: Send delete request
        ASSERT: Verify 200 response and success message
        """
        # ARRANGE
        email = "michael@mergington.edu"  # In Chess Club
        activity_name = "Chess Club"
        
        # ACT
        response = client.delete(
            f"/activities/{activity_name}/unregister?email={email}",
            params={"email": email}
        )
        
        # ASSERT
        assert response.status_code == 200
        assert "Unregistered" in response.json()["message"]

    def test_unregister_removes_participant_from_list(self, client):
        """Test that unregister actually removes participant.
        
        ARRANGE: Select student in activity
        ACT: Unregister student, then fetch activities
        ASSERT: Verify participant is no longer in list
        """
        # ARRANGE
        email = "michael@mergington.edu"
        activity_name = "Chess Club"
        
        # ACT
        delete_response = client.delete(
            f"/activities/{activity_name}/unregister?email={email}",
            params={"email": email}
        )
        activities_response = client.get("/activities")
        
        # ASSERT
        assert delete_response.status_code == 200
        activities = activities_response.json()
        assert email not in activities[activity_name]["participants"]

    def test_unregister_nonexistent_participant_fails(self, client):
        """Test that unregister of non-registered student returns 404.
        
        ARRANGE: Select student not in activity
        ACT: Attempt to unregister
        ASSERT: Verify 404 status
        """
        # ARRANGE
        email = "notregistered@mergington.edu"
        activity_name = "Chess Club"
        
        # ACT
        response = client.delete(
            f"/activities/{activity_name}/unregister?email={email}",
            params={"email": email}
        )
        
        # ASSERT
        assert response.status_code == 404
        assert "not registered" in response.json()["detail"].lower()

    def test_unregister_invalid_activity_fails(self, client):
        """Test that unregister from nonexistent activity returns 404.
        
        ARRANGE: Select fake activity name
        ACT: Attempt unregister from invalid activity
        ASSERT: Verify 404 status
        """
        # ARRANGE
        email = "student@mergington.edu"
        activity_name = "Fake Activity That Does Not Exist"
        
        # ACT
        response = client.delete(
            f"/activities/{activity_name}/unregister?email={email}",
            params={"email": email}
        )
        
        # ASSERT
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_unregister_then_signup_again_succeeds(self, client):
        """Test that student can signup again after unregistering.
        
        ARRANGE: Student in activity
        ACT: Unregister, then signup again
        ASSERT: Verify both operations succeed
        """
        # ARRANGE
        email = "michael@mergington.edu"
        activity_name = "Chess Club"
        
        # ACT: Unregister
        delete_response = client.delete(
            f"/activities/{activity_name}/unregister?email={email}",
            params={"email": email}
        )
        
        # ACT: Signup again
        signup_response = client.post(
            f"/activities/{activity_name}/signup?email={email}",
            params={"email": email}
        )
        
        # ASSERT
        assert delete_response.status_code == 200
        assert signup_response.status_code == 200
        
        activities_response = client.get("/activities")
        activities = activities_response.json()
        assert email in activities[activity_name]["participants"]
