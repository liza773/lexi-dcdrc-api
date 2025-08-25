from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_states():
    r = client.get("/states")
    assert r.status_code == 200
    assert isinstance(r.json(), list)

def test_search_mock():
    r = client.post("/cases/by-complainant", json={
        "state": "KARNATAKA",
        "commission": "Bangalore 1st & Rural Additional",
        "search_value": "Reddy"
    })
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)
    if data:
        row = data[0]
        assert "case_number" in row
        assert "document_link" in row
