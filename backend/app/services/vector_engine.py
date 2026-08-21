import json
import numpy as np
from typing import List, Dict, Tuple, Optional

class VectorEngine:
    """
    Real 7-Dimensional Vector Embedding & Mathematical Cosine Similarity Matching Engine
    """
    
    FEATURE_NAMES = [
        "velocity_burst",      # [0] Transactions burst multiplier
        "amount_deviation",   # [1] Amount / Historical average ratio
        "time_delta_inverse", # [2] 1 / Delta t (burst speed)
        "geo_jump_distance",  # [3] Location distance delta (km)
        "drain_velocity",     # [4] Outflow velocity / Drain rate
        "fan_out_dispersion", # [5] Multi-recipient dispersal ratio
        "network_hop_depth"   # [6] Downstream graph hop depth
    ]

    # Baseline Centroids for Known Fraud Campaigns
    BASELINE_CAMPAIGNS = {
        "CAMP-024-MULE-SWARM": {
            "name": "Coordinated Fast-Mule Dispersal (Campaign #024)",
            "description": "Multi-victim phishing swarm funneling to rapid offshore sink",
            # [velocity, amount_dev, time_inv, geo_jump, drain_vel, fan_out, hop_depth]
            "centroid": np.array([0.92, 0.88, 0.95, 0.82, 0.94, 0.78, 0.85], dtype=float)
        },
        "CAMP-019-NIGHT-SIPHON": {
            "name": "Nocturnal High-Value Siphon Ring",
            "description": "Dormant account takeover during off-hours with instant liquidation",
            "centroid": np.array([0.45, 0.96, 0.35, 0.90, 0.98, 0.30, 0.70], dtype=float)
        },
        "CAMP-031-CIRCULAR-WASH": {
            "name": "Circular Ring Laundering Pattern",
            "description": "Layered micro-transfers hopping across 3+ intermediate mule accounts",
            "centroid": np.array([0.85, 0.60, 0.90, 0.40, 0.80, 0.95, 0.95], dtype=float)
        }
    }

    def __init__(self):
        # Normalize baseline centroids
        self.campaigns: Dict[str, Dict] = {}
        for cid, data in self.BASELINE_CAMPAIGNS.items():
            vec = data["centroid"]
            norm = np.linalg.norm(vec)
            normalized_vec = vec / norm if norm > 0 else vec
            self.campaigns[cid] = {
                "name": data["name"],
                "description": data["description"],
                "centroid": normalized_vec
            }

    def extract_feature_vector(
        self,
        amount: float,
        historical_avg: float,
        txns_last_hour: int,
        seconds_since_last_txn: float,
        geo_jump_km: float,
        outflow_drain_rate: float = 0.0,
        fan_out_ratio: float = 0.0,
        hop_depth: int = 1
    ) -> np.ndarray:
        """
        Extracts and normalizes the 7-dimensional behavioral feature vector from transaction attributes.
        """
        # 1. Velocity Burst: normal is 1-2 per hour, >5 is high burst
        f1_velocity = min(txns_last_hour / 6.0, 1.0)
        
        # 2. Amount Deviation: ratio of amount to historical average
        hist_avg = max(historical_avg, 100.0)
        ratio = amount / hist_avg
        f2_amount = min(ratio / 10.0, 1.0)
        
        # 3. Time Delta Inverse: if txn happened in <60s, burst is 1.0
        delta = max(seconds_since_last_txn, 1.0)
        f3_time_inv = min(60.0 / delta, 1.0)
        
        # 4. Geo Jump: >500km jump gets 1.0
        f4_geo = min(geo_jump_km / 500.0, 1.0)
        
        # 5. Drain Velocity: rapid liquidation ratio
        f5_drain = min(max(outflow_drain_rate, 0.0), 1.0)
        
        # 6. Fan-out ratio
        f6_fan_out = min(max(fan_out_ratio, 0.0), 1.0)
        
        # 7. Hop Depth: 1 to 4 hops
        f7_hop = min(hop_depth / 4.0, 1.0)

        raw_vector = np.array([
            f1_velocity,
            f2_amount,
            f3_time_inv,
            f4_geo,
            f5_drain,
            f6_fan_out,
            f7_hop
        ], dtype=float)

        # Normalize to unit Euclidean norm (L2 norm)
        norm = np.linalg.norm(raw_vector)
        if norm > 0:
            unit_vector = raw_vector / norm
        else:
            unit_vector = raw_vector

        return unit_vector

    def calculate_cosine_similarity(self, vec_a: np.ndarray, vec_b: np.ndarray) -> float:
        """
        Calculates mathematical Cosine Similarity between two unit vectors:
        Cosine Similarity(A, B) = (A . B) / ( ||A|| * ||B|| )
        """
        norm_a = np.linalg.norm(vec_a)
        norm_b = np.linalg.norm(vec_b)
        if norm_a == 0 or norm_b == 0:
            return 0.0
        dot_product = np.dot(vec_a, vec_b)
        similarity = float(dot_product / (norm_a * norm_b))
        return max(0.0, min(similarity, 1.0))

    def match_campaign(self, feature_vector: np.ndarray) -> Tuple[Optional[str], Optional[str], float]:
        """
        Compares feature vector against all active campaign centroids.
        Returns: (matched_campaign_id, matched_campaign_name, highest_similarity)
        """
        best_cid = None
        best_name = None
        highest_sim = 0.0

        for cid, data in self.campaigns.items():
            sim = self.calculate_cosine_similarity(feature_vector, data["centroid"])
            if sim > highest_sim:
                highest_sim = sim
                best_cid = cid
                best_name = data["name"]

        return best_cid, best_name, highest_sim

# Singleton instance
vector_engine = VectorEngine()
