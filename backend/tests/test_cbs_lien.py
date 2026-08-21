import json
import pytest
from app.integrations.cbs.lien_dispatcher import cbs_lien_dispatcher
from app.integrations.cbs.mock_cbs_server import mock_cbs_server

def test_dispatch_cbs_lien():
    """Verify automated CBS debit lien dispatch produces valid signature and response"""
    res = cbs_lien_dispatcher.dispatch_lien_hold(
        account_id="MULE_LAYER1_001",
        amount=49000.0,
        reason="Mule Ring Laundering Intercepted",
        matched_campaign="CAMP-024-MULE-SWARM",
        risk_score=0.96
    )

    assert res["status"] == "HOLD_PLACED"
    assert res["account_id"] == "MULE_LAYER1_001"
    assert res["amount_held"] == 49000.0
    assert len(res["signature"]) == 64  # SHA-256 hex length

def test_mock_cbs_server_signature_verification():
    """Verify mock Core Banking System validates HMAC signatures properly"""
    payload = {
        "account_id": "MULE_TEST_ACCT",
        "compliance_authority": "RBI_FRAUD_INTERCEPTION_FRAMEWORK",
        "hold_amount_inr": 25000.0,
        "hold_type": "DEBIT_BLOCK_PRE_LOSS",
        "lien_reference": "LIEN-TEST-001",
        "matched_campaign": "CAMP-024",
        "reason": "Test Lien Hold",
        "risk_score": 0.95,
        "timestamp": "2026-08-21T12:00:00Z"
    }

    payload_json = json.dumps(payload, sort_keys=True)
    valid_sig = cbs_lien_dispatcher.generate_hmac_signature(payload_json.encode("utf-8"))

    # Valid signature
    res = mock_cbs_server.receive_lien_hold(payload, valid_sig)
    assert res["status"] == "SUCCESS"
    assert res["hold_active"] is True

    # Invalid signature
    res_bad = mock_cbs_server.receive_lien_hold(payload, "bad_signature_000000000000000000000000000000000000000000000000000000000000")
    assert res_bad["status"] == "REJECTED"
