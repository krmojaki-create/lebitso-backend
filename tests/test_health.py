import os

from fastapi.testclient import TestClient

os.environ.setdefault("ALLOW_INSECURE_AUTH", "true")
os.environ.setdefault("FIREBASE_CREDENTIALS_PATH", "./_missing_firebase.json")

from app.main import app

client = TestClient(app)


def test_health_ok():
    response = client.get("/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["service"] == "Baby Name Backend API"
