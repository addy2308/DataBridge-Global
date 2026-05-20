import requests
import pytest

BASE_URL = "http://localhost:5000"

def test_health():
    resp = requests.get(f"{BASE_URL}/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"

def test_countries_endpoint():
    resp = requests.get(f"{BASE_URL}/api/countries")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    if len(data) > 0:
        assert "code" in data[0]
        assert "name" in data[0]

def test_predict():
    resp = requests.get(f"{BASE_URL}/predict?country=KE")
    assert resp.status_code == 200
    data = resp.json()
    assert "crisis_risk_next_year" in data
    assert "confidence" in data
    assert "risk_level" in data

def test_metrics():
    resp = requests.get(f"{BASE_URL}/api/metrics")
    assert resp.status_code == 200
    data = resp.json()
    assert "accuracy" in data or "error" in data  # might be 404 if not trained

if __name__ == "__main__":
    pytest.main([__file__])