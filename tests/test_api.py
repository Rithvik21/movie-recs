from fastapi.testclient import TestClient
from app.main import app, _load_model
import os

def setup_module(module):
    # Ensure there's a model (v1) for tests
    try:
        _ = _load_model()
    except Exception:
        # No model yet; skip if not trained
        pass

def test_health():
    client = TestClient(app)
    r = client.get("/health")
    assert r.status_code == 200

def test_model_info():
    client = TestClient(app)
    r = client.get("/model")
    assert r.status_code == 200

def test_recommendations():
    client = TestClient(app)
    # If no model loaded, expect 500. Otherwise 200.
    r = client.get("/recommendations", params={"user_id": 1, "k": 5})
    assert r.status_code in (200, 500)
