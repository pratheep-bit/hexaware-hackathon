import pytest
from app.integrations.gateway.iso20022_parser import iso20022_engine
from app.integrations.gateway.circuit_breaker import gateway_circuit_breaker

def test_parse_pacs008_message():
    """Verify ISO 20022 pacs.008 message parses into FraudGuard format"""
    pacs008_sample = {
        "Document": {
            "FIToFICstmrCdtTrf": {
                "GrpHdr": {
                    "MsgId": "ISO-UPI-992144"
                },
                "CdtTrfTxInf": {
                    "IntrBkSttlmAmt": {
                        "Value": 49000.0,
                        "Ccy": "INR"
                    },
                    "Dbtr": {
                        "Nm": "Rajesh Varma"
                    },
                    "DbtrAcct": {
                        "Id": {
                            "Othr": {
                                "Id": "user_rajesh@oksbi"
                            }
                        }
                    },
                    "Cdtr": {
                        "Nm": "Rahul Kumar"
                    },
                    "CdtrAcct": {
                        "Id": {
                            "Othr": {
                                "Id": "mule_hub_001@icici"
                            }
                        }
                    },
                    "SplmtryData": {
                        "Envlp": {
                            "HistoricalAvgAmount": 1200.0,
                            "TransactionsLastHour": 5,
                            "SecondsSinceLastTxn": 30.0,
                            "GeoJumpKm": 420.0
                        }
                    }
                }
            }
        }
    }

    parsed = iso20022_engine.parse_pacs008(pacs008_sample)
    assert parsed["txn_id"] == "ISO-UPI-992144"
    assert parsed["sender_id"] == "user_rajesh@oksbi"
    assert parsed["receiver_id"] == "mule_hub_001@icici"
    assert parsed["amount"] == 49000.0
    assert parsed["transactions_last_hour"] == 5

def test_generate_pacs002_rejection():
    """Verify BLOCK decision produces pacs.002 with status RJCT and code FRAD"""
    eval_mock = {
        "txn_id": "TXN-MOCK-001",
        "decision": "BLOCK",
        "risk_score": 0.94,
        "xai_reason": "Coordinated Fast-Mule Dispersal Pattern",
        "cosine_similarity": 0.98,
        "matched_campaign_id": "CAMP-024-MULE-SWARM",
        "latency_ms": 0.72
    }

    pacs002 = iso20022_engine.generate_pacs002(eval_mock)
    tx_info = pacs002["Document"]["FIToFIPmtStsRpt"]["TxInfAndSts"]

    assert tx_info["TxSts"] == "RJCT"
    assert tx_info["StsRsnInf"]["Rsn"]["Cd"] == "FRAD"
    assert "Coordinated Fast-Mule" in tx_info["StsRsnInf"]["AddtlInf"]

def test_generate_pacs002_acceptance():
    """Verify ALLOW decision produces pacs.002 with status ACTC and code AC00"""
    eval_mock = {
        "txn_id": "TXN-SAFE-001",
        "decision": "ALLOW",
        "risk_score": 0.12,
        "latency_ms": 0.45
    }

    pacs002 = iso20022_engine.generate_pacs002(eval_mock)
    tx_info = pacs002["Document"]["FIToFIPmtStsRpt"]["TxInfAndSts"]

    assert tx_info["TxSts"] == "ACTC"
    assert tx_info["StsRsnInf"]["Rsn"]["Cd"] == "AC00"

def test_circuit_breaker_guard():
    """Verify circuit breaker executes function safely within timeout"""
    def fast_func(p):
        return {"decision": "ALLOW", "risk_score": 0.1}

    res = gateway_circuit_breaker.execute_with_guard(fast_func, {"amount": 500.0})
    assert res["decision"] == "ALLOW"
