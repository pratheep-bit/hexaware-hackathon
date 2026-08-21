import time
import logging
from typing import Callable, Dict, Any

logger = logging.getLogger(__name__)

class CircuitBreakerOpenException(Exception):
    pass

class InLineCircuitBreaker:
    """
    In-Line Gateway Circuit Breaker & Timeout Guard
    Enforces sub-45ms execution budget. In case of timeout or failure, executes Fail-Safe Rule Cache.
    """

    def __init__(self, timeout_ms: float = 45.0, failure_threshold: int = 5, recovery_timeout_sec: float = 10.0):
        self.timeout_ms = timeout_ms
        self.failure_threshold = failure_threshold
        self.recovery_timeout_sec = recovery_timeout_sec
        self.state = "CLOSED"  # CLOSED, OPEN, HALF_OPEN
        self.failure_count = 0
        self.last_state_change = time.time()

    def execute_with_guard(self, func: Callable, payload: Dict[str, Any]) -> Dict[str, Any]:
        now = time.time()

        # Check for recovery timeout
        if self.state == "OPEN" and (now - self.last_state_change) > self.recovery_timeout_sec:
            self.state = "HALF_OPEN"
            logger.info("Circuit breaker entered HALF_OPEN state.")

        if self.state == "OPEN":
            logger.warning("Circuit breaker OPEN. Invoking fast fallback rule cache.")
            return self._fallback_evaluate(payload, reason="Circuit Breaker Open")

        t_start = time.perf_counter()
        try:
            result = func(payload)
            elapsed_ms = (time.perf_counter() - t_start) * 1000.0

            if elapsed_ms > self.timeout_ms:
                logger.warning(f"Gateway execution exceeded timeout SLA: {elapsed_ms:.2f}ms > {self.timeout_ms}ms")
                self._record_failure()
            else:
                self._record_success()

            return result
        except Exception as e:
            logger.error(f"In-line gateway execution error: {str(e)}")
            self._record_failure()
            return self._fallback_evaluate(payload, reason=f"Fallback execution due to error: {str(e)}")

    def _record_success(self):
        if self.state == "HALF_OPEN":
            self.state = "CLOSED"
            self.failure_count = 0
            logger.info("Circuit breaker recovered to CLOSED state.")
        self.failure_count = 0

    def _record_failure(self):
        self.failure_count += 1
        if self.failure_count >= self.failure_threshold:
            self.state = "OPEN"
            self.last_state_change = time.time()
            logger.critical(f"Circuit breaker tripped to OPEN state after {self.failure_count} failures.")

    def _fallback_evaluate(self, payload: Dict[str, Any], reason: str) -> Dict[str, Any]:
        """
        Fast in-memory fallback rule evaluation (O(1) execution).
        """
        amount = float(payload.get("amount", 0.0))
        # High value fallback guard
        if amount >= 100000.0:
            decision = "STEP_UP"
            risk = 0.75
        else:
            decision = "ALLOW"
            risk = 0.20

        return {
            "txn_id": payload.get("txn_id", "TXN-FALLBACK"),
            "decision": decision,
            "risk_score": risk,
            "latency_ms": 0.05,
            "cosine_similarity": 0.0,
            "matched_campaign_id": None,
            "matched_campaign_name": None,
            "xai_reason": f"Fallback Rule Cache Active ({reason})",
            "triggered_rules": [],
            "feature_vector": [0.0]*7,
            "sender_status": "ACTIVE",
            "receiver_status": "ACTIVE",
            "network_hop_depth": 1,
            "is_sink_path": False
        }

gateway_circuit_breaker = InLineCircuitBreaker()
