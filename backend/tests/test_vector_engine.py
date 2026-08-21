import pytest
import numpy as np
from app.services.vector_engine import vector_engine

def test_feature_vector_dimension():
    """Verify feature vector length is strictly 7 dimensions"""
    vec = vector_engine.extract_feature_vector(
        amount=1000.0,
        historical_avg=1000.0,
        txns_last_hour=1,
        seconds_since_last_txn=3600.0,
        geo_jump_km=0.0
    )
    assert len(vec) == 7
    assert isinstance(vec, np.ndarray)

def test_unit_euclidean_norm():
    """Verify vector is normalized to unit L2 norm: ||v||_2 = 1.0"""
    test_cases = [
        (500.0, 500.0, 1, 1000.0, 0.0),
        (49000.0, 1200.0, 6, 20.0, 500.0),
        (100.0, 5000.0, 0, 86400.0, 0.0)
    ]
    for amt, hist, txns, dt, geo in test_cases:
        vec = vector_engine.extract_feature_vector(amt, hist, txns, dt, geo)
        norm = np.linalg.norm(vec)
        assert abs(norm - 1.0) < 1e-4, f"Norm {norm} is not unit for inputs"

def test_cosine_similarity_bounds():
    """Verify cosine similarity is always bounded in [0.0, 1.0]"""
    v1 = np.array([1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0])
    v2 = np.array([0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0])
    v3 = np.array([1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0])

    sim_orthogonal = vector_engine.calculate_cosine_similarity(v1, v2)
    sim_identical = vector_engine.calculate_cosine_similarity(v1, v3)

    assert sim_orthogonal == 0.0
    assert abs(sim_identical - 1.0) < 1e-4

def test_campaign_matching():
    """Verify high-anomaly fraud vector matches Campaign #024"""
    fraud_vec = np.array([0.92, 0.88, 0.95, 0.82, 0.94, 0.78, 0.85])
    norm = np.linalg.norm(fraud_vec)
    fraud_vec = fraud_vec / norm

    cid, cname, sim = vector_engine.match_campaign(fraud_vec)
    assert cid == "CAMP-024-MULE-SWARM"
    assert sim > 0.95
