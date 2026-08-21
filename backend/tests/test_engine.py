import pytest
import numpy as np
from app.services.vector_engine import vector_engine
from app.services.graph_service import graph_service
from app.services.rule_engine import rule_engine
from app.services.decision_engine import decision_engine

def test_vector_engine_unit_norm():
    vec = vector_engine.extract_feature_vector(
        amount=49000.0,
        historical_avg=1200.0,
        txns_last_hour=5,
        seconds_since_last_txn=35.0,
        geo_jump_km=450.0
    )
    assert len(vec) == 7
    norm = np.linalg.norm(vec)
    assert abs(norm - 1.0) < 1e-4

def test_cosine_similarity_identical():
    v1 = np.array([0.5, 0.5, 0.5, 0.5, 0.0, 0.0, 0.0])
    v1 = v1 / np.linalg.norm(v1)
    sim = vector_engine.calculate_cosine_similarity(v1, v1)
    assert abs(sim - 1.0) < 1e-4

def test_graph_service_topology():
    top = graph_service.get_topology()
    assert top["total_nodes"] >= 6
    assert top["total_edges"] >= 4
    assert top["active_mule_rings"] >= 2

def test_graph_service_freeze_unfreeze():
    target = "FOREIGN_SINK_99"
    ok, msg = graph_service.freeze_node(target)
    assert ok is True
    assert graph_service.is_node_frozen(target) is True

    ok_un, msg_un = graph_service.unfreeze_node(target)
    assert ok_un is True
    assert graph_service.is_node_frozen(target) is False

def test_decision_engine_safe_txn():
    payload = {
        "sender_id": "USER_SUNIL_SAFE",
        "receiver_id": "MERCHANT_SWIGGY",
        "amount": 350.0,
        "historical_avg_amount": 400.0,
        "transactions_last_hour": 1,
        "seconds_since_last_txn": 7200.0,
        "geo_jump_km": 0.0
    }
    result = decision_engine.evaluate(payload)
    assert result["decision"] == "ALLOW"
    assert result["risk_score"] < 0.70
    assert result["latency_ms"] < 85.0

def test_decision_engine_fraud_intercept():
    payload = {
        "sender_id": "VICTIM_RAJESH_01",
        "receiver_id": "MULE_LAYER1_001",
        "amount": 49000.0,
        "historical_avg_amount": 1200.0,
        "transactions_last_hour": 5,
        "seconds_since_last_txn": 28.0,
        "geo_jump_km": 420.0
    }
    result = decision_engine.evaluate(payload)
    assert result["decision"] == "BLOCK"
    assert result["risk_score"] >= 0.85
    assert result["matched_campaign_id"] is not None
    assert result["latency_ms"] < 85.0
