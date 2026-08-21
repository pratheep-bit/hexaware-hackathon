import hmac
import hashlib
import json
import logging
from typing import Dict, Any, Optional

from app.config import settings

logger = logging.getLogger(__name__)

class MockCBSServer:
    """
    Mock Core Banking System (Finacle / TCS BaNCS Simulator)
    Receives lien requests, verifies HMAC-SHA256 signatures, and confirms ledger holds.
    """

    def __init__(self, secret_key: Optional[str] = None):
        self.secret_key = secret_key or settings.CBS_HMAC_SECRET
        self.ledger_holds: Dict[str, Dict[str, Any]] = {}

    def receive_lien_hold(self, payload: Dict[str, Any], signature: str) -> Dict[str, Any]:
        payload_json = json.dumps(payload, sort_keys=True)
        expected_sig = hmac.new(self.secret_key.encode("utf-8"), payload_json.encode("utf-8"), hashlib.sha256).hexdigest()

        if not hmac.compare_digest(signature, expected_sig):
            logger.error("CBS Webhook Rejected: Invalid HMAC signature")
            return {"status": "REJECTED", "error": "Invalid HMAC signature"}

        account_id = payload["account_id"]
        hold_ref = payload["lien_reference"]
        self.ledger_holds[account_id] = payload

        logger.info(f"CBS Ledger Updated: Account {account_id} marked DEBIT_HOLD. Ref={hold_ref}")
        return {
            "status": "SUCCESS",
            "cbs_confirmation_id": f"CBS-CONF-{hold_ref}",
            "account_id": account_id,
            "hold_active": True
        }

mock_cbs_server = MockCBSServer()
