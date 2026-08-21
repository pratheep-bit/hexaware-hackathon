import time
import uuid
import logging
from typing import Dict, Any, List
from datetime import datetime, timezone

from app.config import settings
from app.services.rule_engine import rule_engine
from app.services.vector_engine import vector_engine
from app.services.graph_service import graph_service

logger = logging.getLogger(__name__)

class DecisionEngine:
    """
    Unified Real-Time Decisioning Engine
    Synthesizes Rule Multipliers (35%) + Vector Cosine Math (45%) + Graph Topology (20%) in <1ms.
    """

    def evaluate(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        start_time = time.perf_counter()
        txn_id = payload.get("txn_id") or f"TXN-{uuid.uuid4().hex[:8].upper()}"

        sender_id = payload["sender_id"]
        receiver_id = payload["receiver_id"]
        amount = float(payload["amount"])
        historical_avg = float(payload.get("historical_avg_amount", 1200.0))
        txns_last_hour = int(payload.get("transactions_last_hour", 1))
        seconds_since_last = float(payload.get("seconds_since_last_txn", 3600.0))
        geo_jump_km = float(payload.get("geo_jump_km", 0.0))
        sender_name = payload.get("sender_name", "Sender")
        receiver_name = payload.get("receiver_name", "Receiver")

        # 1. Fast Check: Frozen Node Check
        if graph_service.is_node_frozen(sender_id) or graph_service.is_node_frozen(receiver_id):
            elapsed_ms = (time.perf_counter() - start_time) * 1000.0
            return {
                "txn_id": txn_id,
                "decision": "BLOCK",
                "risk_score": 1.0,
                "latency_ms": round(elapsed_ms, 2),
                "cosine_similarity": 1.0,
                "matched_campaign_id": "CAMP-FROZEN-NODE-BLOCK",
                "matched_campaign_name": "Terminal Frozen Node Block",
                "xai_reason": "Account is in hard FROZEN state by security protocol.",
                "triggered_rules": [{
                    "rule_name": "RULE_FROZEN_ACCOUNT_LOCK",
                    "score": 1.0,
                    "triggered": True,
                    "description": "Account is in hard frozen state"
                }],
                "feature_vector": [1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0],
                "sender_status": "FROZEN" if graph_service.is_node_frozen(sender_id) else "ACTIVE",
                "receiver_status": "FROZEN" if graph_service.is_node_frozen(receiver_id) else "ACTIVE",
                "network_hop_depth": 0,
                "is_sink_path": True
            }

        # 2. Graph Traversal Context
        graph_ctx = graph_service.analyze_graph_context(sender_id, receiver_id)
        receiver_meta = graph_service.node_metadata.get(receiver_id, {})
        receiver_type = receiver_meta.get("type", "STANDARD")

        # 3. Behavioral Rules Evaluation (5 Rules)
        rule_details, rule_agg_score = rule_engine.evaluate_rules(
            amount=amount,
            historical_avg=historical_avg,
            txns_last_hour=txns_last_hour,
            seconds_since_last_txn=seconds_since_last,
            geo_jump_km=geo_jump_km,
            receiver_type=receiver_type
        )

        # 4. Vector Extraction & Cosine Similarity Match
        feature_vec = vector_engine.extract_feature_vector(
            amount=amount,
            historical_avg=historical_avg,
            txns_last_hour=txns_last_hour,
            seconds_since_last_txn=seconds_since_last,
            geo_jump_km=geo_jump_km,
            outflow_drain_rate=0.95 if "MULE" in receiver_type else 0.1,
            fan_out_ratio=0.85 if txns_last_hour > 2 else 0.1,
            hop_depth=graph_ctx["hop_depth"]
        )

        matched_cid, matched_cname, cosine_sim = vector_engine.match_campaign(feature_vec)

        # 5. Composite Risk Calculation
        # Weights: 35% Rules + 45% Vector Cosine Similarity + 20% Graph Sink Proximity
        graph_proximity = graph_ctx["proximity_score"]
        final_risk = (settings.WEIGHT_RULES * rule_agg_score) + \
                     (settings.WEIGHT_VECTOR * cosine_sim) + \
                     (settings.WEIGHT_GRAPH * graph_proximity)
        final_risk = max(0.0, min(final_risk, 1.0))

        # 6. Action Categorization (3-Tier Protocol)
        if final_risk >= settings.RISK_THRESHOLD_BLOCK:
            decision = "BLOCK"
            if matched_cname:
                xai_reason = f"High similarity ({cosine_sim*100:.1f}%) with {matched_cname} & rapid downstream hop"
            else:
                xai_reason = "Multi-anomaly burst detected with high probability of terminal cashout"
        elif final_risk >= settings.RISK_THRESHOLD_ALLOW:
            decision = "STEP_UP"
            xai_reason = "Elevated risk profile detected. Step-Up biometric / MFA verification required."
        else:
            decision = "ALLOW"
            xai_reason = "Normal behavioral transaction profile within authorized parameters."

        elapsed_ms = (time.perf_counter() - start_time) * 1000.0

        # 7. Record transaction into NetworkX Graph
        now_str = datetime.now(timezone.utc).isoformat()
        graph_service.record_transaction(
            sender_id=sender_id,
            receiver_id=receiver_id,
            amount=amount,
            timestamp_str=now_str,
            decision=decision,
            risk=round(final_risk, 3),
            sender_name=sender_name,
            receiver_name=receiver_name
        )

        return {
            "txn_id": txn_id,
            "decision": decision,
            "risk_score": round(final_risk, 3),
            "latency_ms": round(elapsed_ms, 2),
            "cosine_similarity": round(cosine_sim, 3),
            "matched_campaign_id": matched_cid,
            "matched_campaign_name": matched_cname,
            "xai_reason": xai_reason,
            "triggered_rules": rule_details,
            "feature_vector": [round(float(x), 4) for x in feature_vec.tolist()],
            "sender_status": graph_ctx["sender_status"],
            "receiver_status": graph_ctx["receiver_status"],
            "network_hop_depth": graph_ctx["hop_depth"],
            "is_sink_path": graph_ctx["is_sink_path"]
        }

# Singleton instance
decision_engine = DecisionEngine()
