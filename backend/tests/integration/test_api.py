import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

@pytest.fixture
def mock_master_agent_run(mocker):
    # Mock the MasterAgent.run method to avoid full execution in integration test
    # (Unit tests cover agents; here we test API plumbing)
    return mocker.patch("app.agents.master.MasterAgent.run", 
                        return_value={"status": "completed", "summary": "Done"})

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_start_research_flow(mock_master_agent_run):
    # 1. Start
    payload = {"query": "Test Topic"}
    response = client.post("/api/v1/research/start", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "job_id" in data
    job_id = data["job_id"]
    
    # 2. Check Status (Immediately should be pending or running)
    response = client.get(f"/api/v1/research/status/{job_id}")
    assert response.status_code == 200
    status_data = response.json()
    assert status_data["job_id"] == job_id
    assert status_data["status"] in ["pending", "running", "completed"]
