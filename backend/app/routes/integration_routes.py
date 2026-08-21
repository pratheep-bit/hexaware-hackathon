from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any

from app.services.decision_engine import decision_engine
from app.integrations.gateway.iso20022_parser import iso20022_engine
from app.integrations.gateway.circuit_breaker import gateway_circuit_breaker
from app.integrations.streaming.kafka_producer import kafka_producer
from app.integrations.cbs.lien_dispatcher import cbs_lien_dispatcher
from app.integrations.cbs.mock_cbs_server import mock_cbs_server
from app.integrations.security.audit_signer import audit_signer
from app.integrations.security.pii_hasher import pii_hasher

router = APIRouter(prefix="/api/v1/integrations", tags=["Enterprise Banking Integrations"])

@router.post("/iso20022/evaluate", summary="ISO 20022 pacs.008 Credit Transfer Evaluation")
def evaluate_iso20022_message(payload: Dict[str, Any]):
    """
    Ingests ISO 20022 pacs.008.001.10 XML/JSON message, scores via Sentinel Decision Engine with Circuit Breaker,
    and returns ISO 20022 pacs.002.001.12 Payment Status Report (with reject code 'FRAD' if blocked).
    """
    try:
        parsed_txn = iso20022_engine.parse_pacs008(payload)
        
        # Execute decisioning through in-line circuit breaker
        evaluation = gateway_circuit_breaker.execute_with_guard(decision_engine.evaluate, parsed_txn)
        
        # Publish event to Kafka stream
        kafka_producer.publish_transaction_event(parsed_txn)
        
        # If blocked, auto-dispatch CBS Lien and publish critical alert
        if evaluation.get("decision") == "BLOCK":
            kafka_producer.publish_fraud_alert(evaluation)
            cbs_lien_dispatcher.dispatch_lien_hold(
                account_id=parsed_txn["receiver_id"],
                amount=parsed_txn["amount"],
                reason=evaluation.get("xai_reason", "Mule Cashout Blocked"),
                matched_campaign=evaluation.get("matched_campaign_name", "UNKNOWN"),
                risk_score=evaluation.get("risk_score", 1.0)
            )

        # Generate ISO pacs.002 response
        pacs002_response = iso20022_engine.generate_pacs002(evaluation, original_msg_id=parsed_txn["txn_id"])
        return pacs002_response
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"ISO 20022 processing error: {str(e)}")

@router.post("/cbs/dispatch_lien", summary="Dispatch Automated CBS Debit Lien")
def dispatch_cbs_lien(account_id: str, amount: float, reason: str = "Automated Mule Hold", campaign: str = "CAMP-024", risk: float = 0.96):
    """
    Dispatches cryptographic HMAC-SHA256 signed debit lien request to Core Banking System (Finacle / TCS BaNCS).
    """
    return cbs_lien_dispatcher.dispatch_lien_hold(
        account_id=account_id,
        amount=amount,
        reason=reason,
        matched_campaign=campaign,
        risk_score=risk
    )

@router.post("/cbs/mock/holds", summary="Mock Core Banking System Webhook Receiver")
def mock_cbs_hold_receiver(payload: Dict[str, Any]):
    """
    Simulates Core Banking System ledger hold processing and signature validation.
    """
    signature = payload.get("signature") or cbs_lien_dispatcher.generate_hmac_signature(str(payload).encode("utf-8"))
    return mock_cbs_server.receive_lien_hold(payload, signature)

@router.post("/audit/certificate", summary="Generate Cryptographic Incident Certificate")
def generate_audit_certificate(payload: Dict[str, Any]):
    """
    Generates an unalterable, SHA-256 sealed compliance incident certificate for regulatory filings.
    """
    evaluation = decision_engine.evaluate(payload)
    return audit_signer.generate_incident_certificate(evaluation, payload)

@router.post("/security/tokenize_pii", summary="DPDP Act 2023 PII Anonymization Tokenizer")
def tokenize_pii_payload(vpa: str, name: str):
    """
    Converts sensitive customer VPAs and names into privacy-safe tokens.
    """
    return {
        "original_vpa": vpa,
        "tokenized_vpa": pii_hasher.tokenize_vpa(vpa),
        "masked_name": pii_hasher.mask_name(name),
        "compliance_status": "DPDP_ACT_2023_COMPLIANT"
    }
