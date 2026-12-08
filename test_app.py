from app import app


def test_home():
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200
    assert response.get_json()["status"] == "Running"


def test_health():
    client = app.test_client()
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "healthy"


def test_info():
    client = app.test_client()
    response = client.get("/info")
    assert response.status_code == 200
    assert response.get_json()["version"] == "2.0.0"
    assert "environment" in response.get_json()