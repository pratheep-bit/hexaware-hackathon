import uuid
from typing import Dict, Any
from datetime import datetime, timezone

class ISO20022Engine:
    """
    ISO 20022 Financial Messaging Engine
    Parses pacs.008.001.10 (Customer Credit Transfer) and serializes pacs.002.001.12 (Payment Status Report).
    """

    @staticmethod
    def parse_pacs008(pacs008_payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parses ISO 20022 pacs.008 credit transfer message into FraudGuard TransactionRequest format.
        """
        doc = pacs008_payload.get("Document", {}).get("FIToFICstmrCdtTrf", {})
        grpHdr = doc.get("GrpHdr", {})
        cdtTrfTxInf = doc.get("CdtTrfTxInf", [{}])[0] if isinstance(doc.get("CdtTrfTxInf"), list) else doc.get("CdtTrfTxInf", {})

        msg_id = grpHdr.get("MsgId") or f"ISO-{uuid.uuid4().hex[:8].upper()}"
        amount_data = cdtTrfTxInf.get("IntrBkSttlmAmt", {})
        amount = float(amount_data.get("Value", 0.0))

        # Debtor (Sender)
        dbtr = cdtTrfTxInf.get("Dbtr", {})
        dbtrAcct = cdtTrfTxInf.get("DbtrAcct", {}).get("Id", {}).get("Othr", {}).get("Id", "unknown_debtor")
        sender_name = dbtr.get("Nm", "Debtor Account")

        # Creditor (Receiver)
        cdtr = cdtTrfTxInf.get("Cdtr", {})
        cdtrAcct = cdtTrfTxInf.get("CdtrAcct", {}).get("Id", {}).get("Othr", {}).get("Id", "unknown_creditor")
        receiver_name = cdtr.get("Nm", "Creditor Account")

        # Additional Context Data
        supplementary = cdtTrfTxInf.get("SplmtryData", {}).get("Envlp", {})

        return {
            "txn_id": msg_id,
            "sender_id": dbtrAcct,
            "sender_name": sender_name,
            "receiver_id": cdtrAcct,
            "receiver_name": receiver_name,
            "amount": amount,
            "historical_avg_amount": float(supplementary.get("HistoricalAvgAmount", 1200.0)),
            "transactions_last_hour": int(supplementary.get("TransactionsLastHour", 1)),
            "seconds_since_last_txn": float(supplementary.get("SecondsSinceLastTxn", 3600.0)),
            "geo_jump_km": float(supplementary.get("GeoJumpKm", 0.0))
        }

    @staticmethod
    def generate_pacs002(evaluation: Dict[str, Any], original_msg_id: str = None) -> Dict[str, Any]:
        """
        Generates ISO 20022 pacs.002.001.12 Payment Status Report from Decision Engine output.
        If decision is BLOCK -> TX_STATUS = "RJCT" with Reject Reason "FRAD" (Fraudulent Origin).
        If decision is ALLOW -> TX_STATUS = "ACTC" (Accepted Technical Validation).
        """
        decision = evaluation.get("decision", "ALLOW")
        risk_score = evaluation.get("risk_score", 0.0)
        txn_id = evaluation.get("txn_id", original_msg_id or "TXN-UNKNOWN")

        if decision == "BLOCK":
            tx_status = "RJCT"
            status_reason_code = "FRAD"
            status_desc = f"Rejected by FraudGuard Sentinel: {evaluation.get('xai_reason', 'Coordinated fraud pattern detected')}"
        elif decision == "STEP_UP":
            tx_status = "PDNG"
            status_reason_code = "MS03"
            status_desc = "Pending Customer Authentication (Step-Up Biometric Challenge Required)"
        else:
            tx_status = "ACTC"
            status_reason_code = "AC00"
            status_desc = "Accepted Technical Validation"

        return {
            "Document": {
                "FIToFIPmtStsRpt": {
                    "GrpHdr": {
                        "MsgId": f"PACS002-{uuid.uuid4().hex[:8].upper()}",
                        "CreDtTm": datetime.now(timezone.utc).isoformat()
                    },
                    "TxInfAndSts": {
                        "OrgnlMsgId": original_msg_id or txn_id,
                        "OrgnlTxId": txn_id,
                        "TxSts": tx_status,
                        "StsRsnInf": {
                            "Rsn": {
                                "Cd": status_reason_code
                            },
                            "AddtlInf": status_desc
                        },
                        "SplmtryData": {
                            "Envlp": {
                                "RiskScore": risk_score,
                                "CosineSimilarity": evaluation.get("cosine_similarity", 0.0),
                                "MatchedCampaign": evaluation.get("matched_campaign_id"),
                                "ExecutionLatencyMs": evaluation.get("latency_ms", 0.0)
                            }
                        }
                    }
                }
            }
        }

iso20022_engine = ISO20022Engine()
