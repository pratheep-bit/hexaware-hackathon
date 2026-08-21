import pytest
from app.integrations.security.pii_hasher import pii_hasher
from app.integrations.security.audit_signer import audit_signer

def test_dpdp_vpa_tokenization():
    """Verify customer VPA is anonymized while preserving routing handle"""
    tokenized = pii_hasher.tokenize_vpa("rajesh.varma@oksbi")
    assert tokenized.startswith("TOKEN_")
    assert tokenized.endswith("@oksbi")
    assert "rajesh" not in tokenized

def test_name_masking():
    """Verify name masking satisfies DPDP privacy requirements"""
    masked_full = pii_hasher.mask_name("Rajesh Varma")
    assert masked_full == "R****h V."
    
    masked_single = pii_hasher.mask_name("Priya")
    assert masked_single == "P****a"

def test_incident_audit_certificate_generation():
    """Verify cryptographically signed incident certificate produces valid SHA-256 seal"""
    eval_mock = {
        "txn_id": "TXN-AUDIT-99",
        "decision": "BLOCK",
        "risk_score": 0.94,
        "latency_ms": 0.75,
        "cosine_similarity": 0.99,
        "matched_campaign_id": "CAMP-024",
        "matched_campaign_name": "Fast-Mule Dispersal",
        "feature_vector": [0.35, 0.42, 0.42, 0.35, 0.40, 0.35, 0.31],
        "network_hop_depth": 3,
        "is_sink_path": True,
        "xai_reason": "High vector cosine similarity with Campaign #024"
    }

    raw_txn = {
        "sender_id": "user@oksbi",
        "receiver_id": "mule@icici",
        "amount": 49000.0
    }

    cert_res = audit_signer.generate_incident_certificate(eval_mock, raw_txn)
    assert cert_res["status"] == "VALID_SEALED"
    assert "sha256_verification_hash" in cert_res
    assert len(cert_res["sha256_verification_hash"]) == 64
    assert cert_res["certificate"]["transaction_reference"] == "TXN-AUDIT-99"
