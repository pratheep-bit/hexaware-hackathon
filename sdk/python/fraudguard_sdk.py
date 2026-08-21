import time
import json
import urllib.request
import urllib.error
from typing import Dict, Any, Optional

class FraudGuardClient:
    """
    Official Python SDK for FraudGuard AI Sentinel Platform
    Used by payment switch microservices and bank checkout backends.
    """

    def __init__(self, endpoint_url: str = "http://localhost:8088", api_key: Optional[str] = None, timeout: float = 0.5):
        self.endpoint_url = endpoint_url.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout

    def evaluate_payment(
        self,
        sender_id: str,
        receiver_id: str,
        amount: float,
        sender_name: str = "Sender",
        receiver_name: str = "Receiver",
        historical_avg_amount: float = 1200.0,
        transactions_last_hour: int = 1,
        seconds_since_last_txn: float = 3600.0,
        geo_jump_km: float = 0.0,
        device_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Synchronous evaluation request with timeout guard.
        """
        url = f"{self.endpoint_url}/api/v1/transactions/evaluate"
        payload = {
            "sender_id": sender_id,
            "receiver_id": receiver_id,
            "amount": amount,
            "sender_name": sender_name,
            "receiver_name": receiver_name,
            "historical_avg_amount": historical_avg_amount,
            "transactions_last_hour": transactions_last_hour,
            "seconds_since_last_txn": seconds_since_last_txn,
            "geo_jump_km": geo_jump_km,
            "device_id": device_id or "SDK_PYTHON_DEVICE"
        }

        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "User-Agent": "FraudGuard-Python-SDK/2.4.0",
                "Authorization": f"Bearer {self.api_key}" if self.api_key else ""
            },
            method="POST"
        )

        t_start = time.perf_counter()
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                data["client_roundtrip_ms"] = round((time.perf_counter() - t_start) * 1000.0, 2)
                return data
        except Exception as e:
            # Fallback safe mode
            return {
                "decision": "STEP_UP" if amount >= 50000.0 else "ALLOW",
                "risk_score": 0.50,
                "latency_ms": round((time.perf_counter() - t_start) * 1000.0, 2),
                "xai_reason": f"SDK Fail-Safe Mode Active: {str(e)}",
                "fallback_active": True
            }

    def freeze_account(self, account_id: str, reason: str = "Automated SDK trigger") -> Dict[str, Any]:
        url = f"{self.endpoint_url}/api/v1/nodes/{account_id}/freeze"
        req = urllib.request.Request(
            url,
            data=json.dumps({"reason": reason}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
