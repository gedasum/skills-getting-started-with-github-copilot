"""Tests for general app functionality."""


def test_root_redirect(client):
    """Test that root endpoint redirects to static index page.
    
    ARRANGE: No setup needed
    ACT: Make a GET request to /
    ASSERT: Verify redirect to /static/index.html
    """
    # ACT
    response = client.get("/", follow_redirects=False)
    
    # ASSERT
    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"
