import requests
BASE = "http://localhost:5000"
def test_health():
    r = requests.get(f"{BASE}/health")
    assert r.status_code == 200
def test_predict():
    r = requests.get(f"{BASE}/predict?country=KE")
    assert r.status_code == 200
    assert "crisis_risk_next_year" in r.json()
if __name__ == "__main__":
    test_health()
    test_predict()
    print("Tests passed")