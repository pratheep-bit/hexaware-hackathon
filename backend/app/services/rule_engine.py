from typing import List, Dict, Any, Tuple
from datetime import datetime, timezone

class RuleEngine:
    """
    Real Behavioral Heuristics Scoring Engine (5 Dimensions)
    Calculates normalized anomaly multipliers across velocity, amount, geo-travel, nocturnal hours, and node risk.
    """

    def evaluate_rules(
        self,
        amount: float,
        historical_avg: float,
        txns_last_hour: int,
        seconds_since_last_txn: float,
        geo_jump_km: float,
        receiver_type: str = "STANDARD",
        timestamp: datetime = None
    ) -> Tuple[List[Dict[str, Any]], float]:
        if timestamp is None:
            timestamp = datetime.now(timezone.utc)

        results: List[Dict[str, Any]] = []

        # 1. Rule 1: High Velocity Bursts (>3 txns/hr or <60s burst)
        r1_triggered = txns_last_hour >= 4 or seconds_since_last_txn <= 60.0
        r1_score = 0.90 if r1_triggered else (0.40 if txns_last_hour >= 2 else 0.05)
        results.append({
            "rule_name": "RULE_1_VELOCITY_BURST",
            "score": r1_score,
            "triggered": r1_triggered,
            "description": f"Velocity check: {txns_last_hour} txns in last hour (delta: {seconds_since_last_txn:.0f}s)"
        })

        # 2. Rule 2: Amount Multiplier Spike (>3.5x historical average)
        hist = max(historical_avg, 100.0)
        multiplier = amount / hist
        r2_triggered = multiplier >= 3.5
        r2_score = min(multiplier / 10.0, 1.0) if r2_triggered else (0.30 if multiplier > 1.8 else 0.05)
        results.append({
            "rule_name": "RULE_2_AMOUNT_SPIKE",
            "score": r2_score,
            "triggered": r2_triggered,
            "description": f"Amount multiplier {multiplier:.1f}x vs historical mean (₹{hist:,.0f})"
        })

        # 3. Rule 3: Geographical Jump Anomaly (>300 km)
        r3_triggered = geo_jump_km >= 300.0
        r3_score = min(geo_jump_km / 800.0, 1.0) if r3_triggered else 0.05
        results.append({
            "rule_name": "RULE_3_GEO_JUMP",
            "score": r3_score,
            "triggered": r3_triggered,
            "description": f"Geographic jump distance: {geo_jump_km:.0f} km"
        })

        # 4. Rule 4: Nocturnal Drain Window (12 AM - 5 AM)
        hour = timestamp.hour
        r4_triggered = (0 <= hour <= 5) and amount > 5000.0
        r4_score = 0.85 if r4_triggered else 0.05
        results.append({
            "rule_name": "RULE_4_NOCTURNAL_DRAIN",
            "score": r4_score,
            "triggered": r4_triggered,
            "description": f"Transaction hour: {hour:02d}:00 UTC (Nocturnal window: {r4_triggered})"
        })

        # 5. Rule 5: Mule / High-Risk Recipient Connection
        r5_triggered = receiver_type in ("MULE_HOP_1", "MULE_HOP_2", "SINK")
        r5_score = 0.95 if receiver_type == "SINK" else (0.85 if "MULE" in receiver_type else 0.05)
        results.append({
            "rule_name": "RULE_5_MULE_CONNECTION",
            "score": r5_score,
            "triggered": r5_triggered,
            "description": f"Destination node category: {receiver_type}"
        })

        # Weighted aggregate of the 5 rules
        weights = [0.25, 0.25, 0.15, 0.15, 0.20]
        aggregate_rule_score = sum(r["score"] * w for r, w in zip(results, weights))

        return results, float(aggregate_rule_score)

# Singleton instance
rule_engine = RuleEngine()
