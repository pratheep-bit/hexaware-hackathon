import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_endpoint():
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "online"
    assert "FraudGuard" in data["app"]

def test_evaluate_safe_transaction():
    payload = {
        "sender_id": "ananya_r@oksbi",
        "sender_name": "Ananya R.",
        "receiver_id": "swiggy@hdfcbank",
        "receiver_name": "Swiggy UPI",
        "amount": 450.0,
        "historical_avg_amount": 800.0,
        "transactions_last_hour": 1,
        "seconds_since_last_txn": 7200.0,
        "geo_jump_km": 0.0
    }
    res = client.post("/api/v1/transactions/evaluate", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["decision"] == "ALLOW"
    assert data["risk_score"] < 0.70
    assert data["latency_ms"] < 85.0

def test_evaluate_fraud_attack():
    payload = {
        "sender_id": "VICTIM_RAJESH_01",
        "sender_name": "Rajesh V. (Target)",
        "receiver_id": "MULE_LAYER1_001",
        "receiver_name": "Mule Hub A",
        "amount": 49000.0,
        "historical_avg_amount": 1200.0,
        "transactions_last_hour": 6,
        "seconds_since_last_txn": 22.0,
        "geo_jump_km": 420.0
    }
    res = client.post("/api/v1/transactions/evaluate", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["decision"] == "BLOCK"
    assert data["risk_score"] >= 0.85
    assert data["matched_campaign_id"] == "CAMP-024-MULE-SWARM"

def test_graph_topology_endpoint():
    res = client.get("/api/v1/graph/topology")
    assert res.status_code == 200
    data = res.json()
    assert "nodes" in data
    assert "links" in data
    assert len(data["nodes"]) >= 6

def test_stats_endpoint():
    res = client.get("/api/v1/stats")
    assert res.status_code == 200
    data = res.json()
    assert "total_transactions" in data
    assert "average_latency_ms" in data
