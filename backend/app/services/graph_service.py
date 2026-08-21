import networkx as nx
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime

class GraphService:
    """
    NetworkX MultiDiGraph Real-Time Payment Topology and Mule Chain Traversal Service
    """

    def __init__(self):
        self.G = nx.MultiDiGraph()
        self.node_metadata: Dict[str, Dict[str, Any]] = {}
        self._seed_initial_topology()

    def _seed_initial_topology(self):
        """Seed baseline accounts and known mule network nodes"""
        seed_nodes = [
            {
                "id": "VICTIM_RAJESH_01",
                "label": "Rajesh V. (Target)",
                "bank": "HDFC Bank",
                "type": "VICTIM",
                "status": "ACTIVE",
                "risk_tier": "CRITICAL",
                "inflow": 120000.0,
                "outflow": 49000.0
            },
            {
                "id": "VICTIM_PRIYA_02",
                "label": "Priya S. (Phishing Victim)",
                "bank": "ICICI Bank",
                "type": "VICTIM",
                "status": "ACTIVE",
                "risk_tier": "HIGH",
                "inflow": 80000.0,
                "outflow": 48500.0
            },
            {
                "id": "VICTIM_AMIT_03",
                "label": "Amit K. (Phishing Victim)",
                "bank": "Axis Bank",
                "type": "VICTIM",
                "status": "ACTIVE",
                "risk_tier": "HIGH",
                "inflow": 65000.0,
                "outflow": 49000.0
            },
            {
                "id": "MULE_LAYER1_001",
                "label": "Mule Hub A (Karan M.)",
                "bank": "State Bank of India",
                "type": "MULE_HOP_1",
                "status": "FLAGGED",
                "risk_tier": "CRITICAL",
                "inflow": 146500.0,
                "outflow": 145000.0
            },
            {
                "id": "MULE_LAYER2_002",
                "label": "Mule Layer B (Vikram T.)",
                "bank": "Kotak Mahindra Bank",
                "type": "MULE_HOP_2",
                "status": "FLAGGED",
                "risk_tier": "CRITICAL",
                "inflow": 145000.0,
                "outflow": 144200.0
            },
            {
                "id": "FOREIGN_SINK_99",
                "label": "Offshore Terminal Sink",
                "bank": "Overseas Crypto Gateway",
                "type": "SINK",
                "status": "ACTIVE",
                "risk_tier": "CRITICAL",
                "inflow": 480000.0,
                "outflow": 0.0
            },
            {
                "id": "MERCHANT_SWIGGY",
                "label": "Swiggy Delivery UPI",
                "bank": "HDFC Bank",
                "type": "STANDARD",
                "status": "ACTIVE",
                "risk_tier": "LOW",
                "inflow": 4500000.0,
                "outflow": 4200000.0
            },
            {
                "id": "USER_SUNIL_SAFE",
                "label": "Sunil R. (Safe Peer)",
                "bank": "State Bank of India",
                "type": "STANDARD",
                "status": "ACTIVE",
                "risk_tier": "LOW",
                "inflow": 50000.0,
                "outflow": 32000.0
            }
        ]

        for n in seed_nodes:
            nid = n["id"]
            self.G.add_node(nid, **n)
            self.node_metadata[nid] = n

        # Add initial sample edges
        initial_edges = [
            ("VICTIM_PRIYA_02", "MULE_LAYER1_001", 48500.0, "2026-08-21T10:15:00", "BLOCK", 0.94),
            ("VICTIM_AMIT_03", "MULE_LAYER1_001", 49000.0, "2026-08-21T10:18:22", "BLOCK", 0.93),
            ("MULE_LAYER1_001", "MULE_LAYER2_002", 97500.0, "2026-08-21T10:19:05", "BLOCK", 0.96),
            ("MULE_LAYER2_002", "FOREIGN_SINK_99", 97000.0, "2026-08-21T10:19:48", "BLOCK", 0.98),
            ("USER_SUNIL_SAFE", "MERCHANT_SWIGGY", 450.0, "2026-08-21T11:00:10", "ALLOW", 0.08)
        ]

        for src, dst, amt, ts, dec, r in initial_edges:
            self.G.add_edge(src, dst, amount=amt, timestamp=ts, decision=dec, risk=r)

    def register_node_if_absent(self, account_id: str, label: str = "Peer Account", bank: str = "Retail Bank", node_type: str = "STANDARD"):
        if not self.G.has_node(account_id):
            meta = {
                "id": account_id,
                "label": label,
                "bank": bank,
                "type": node_type,
                "status": "ACTIVE",
                "risk_tier": "LOW",
                "inflow": 0.0,
                "outflow": 0.0
            }
            self.G.add_node(account_id, **meta)
            self.node_metadata[account_id] = meta

    def is_node_frozen(self, account_id: str) -> bool:
        if account_id in self.node_metadata:
            return self.node_metadata[account_id].get("status") == "FROZEN"
        return False

    def freeze_node(self, account_id: str) -> Tuple[bool, str]:
        if account_id in self.node_metadata:
            self.node_metadata[account_id]["status"] = "FROZEN"
            self.node_metadata[account_id]["risk_tier"] = "CRITICAL"
            if self.G.has_node(account_id):
                self.G.nodes[account_id]["status"] = "FROZEN"
            return True, f"Account {account_id} has been FROZEN. All incoming/outgoing transactions blocked."
        return False, f"Account {account_id} not found in topology."

    def unfreeze_node(self, account_id: str) -> Tuple[bool, str]:
        if account_id in self.node_metadata:
            self.node_metadata[account_id]["status"] = "ACTIVE"
            if self.G.has_node(account_id):
                self.G.nodes[account_id]["status"] = "ACTIVE"
            return True, f"Account {account_id} has been UNFROZEN."
        return False, f"Account {account_id} not found."

    def record_transaction(
        self,
        sender_id: str,
        receiver_id: str,
        amount: float,
        timestamp_str: str,
        decision: str,
        risk: float,
        sender_name: str = "Sender",
        receiver_name: str = "Receiver"
    ):
        self.register_node_if_absent(sender_id, sender_name)
        self.register_node_if_absent(receiver_id, receiver_name)

        # Update inflows/outflows
        if decision != "BLOCK":
            self.node_metadata[sender_id]["outflow"] += amount
            self.node_metadata[receiver_id]["inflow"] += amount

        # Add directed edge in NetworkX graph
        self.G.add_edge(
            sender_id,
            receiver_id,
            amount=amount,
            timestamp=timestamp_str,
            decision=decision,
            risk=risk
        )

    def analyze_graph_context(self, sender_id: str, receiver_id: str) -> Dict[str, Any]:
        """
        Executes NetworkX graph traversal to check hop depth and proximity to high-risk sinks.
        """
        is_sink_path = False
        hop_depth = 1
        proximity_score = 0.0

        # Check if receiver is a known mule or sink
        receiver_meta = self.node_metadata.get(receiver_id, {})
        receiver_type = receiver_meta.get("type", "STANDARD")

        if receiver_type == "SINK":
            is_sink_path = True
            proximity_score = 0.95
            hop_depth = 1
        elif receiver_type in ("MULE_HOP_1", "MULE_HOP_2"):
            is_sink_path = True
            proximity_score = 0.85
            # Check downstream paths to any known SINK node
            for sink_id, meta in self.node_metadata.items():
                if meta.get("type") == "SINK" and self.G.has_node(receiver_id) and self.G.has_node(sink_id):
                    try:
                        path = nx.shortest_path(self.G, source=receiver_id, target=sink_id)
                        hop_depth = len(path)
                        is_sink_path = True
                        break
                    except nx.NetworkXNoPath:
                        pass
        else:
            # Check if there is an existing path to any flagged sink
            for sink_id, meta in self.node_metadata.items():
                if meta.get("type") == "SINK" and self.G.has_node(sender_id) and self.G.has_node(sink_id):
                    try:
                        path = nx.shortest_path(self.G, source=sender_id, target=sink_id)
                        hop_depth = len(path)
                        if hop_depth <= 4:
                            is_sink_path = True
                            proximity_score = 0.75
                            break
                    except nx.NetworkXNoPath:
                        pass

        return {
            "is_sink_path": is_sink_path,
            "hop_depth": hop_depth,
            "proximity_score": proximity_score,
            "sender_status": self.node_metadata.get(sender_id, {}).get("status", "ACTIVE"),
            "receiver_status": receiver_meta.get("status", "ACTIVE")
        }

    def get_topology(self) -> Dict[str, Any]:
        """
        Exports full node-link graph payload for frontend visualization
        """
        nodes_list = []
        for n, data in self.G.nodes(data=True):
            meta = self.node_metadata.get(n, data)
            nodes_list.append({
                "id": n,
                "label": meta.get("label", n),
                "bank": meta.get("bank", "Bank"),
                "type": meta.get("type", "STANDARD"),
                "status": meta.get("status", "ACTIVE"),
                "inflow": float(meta.get("inflow", 0.0)),
                "outflow": float(meta.get("outflow", 0.0)),
                "risk_tier": meta.get("risk_tier", "LOW")
            })

        links_list = []
        for u, v, k, data in self.G.edges(keys=True, data=True):
            links_list.append({
                "source": u,
                "target": v,
                "amount": float(data.get("amount", 0.0)),
                "timestamp": str(data.get("timestamp", "")),
                "decision": data.get("decision", "ALLOW"),
                "risk": float(data.get("risk", 0.0))
            })

        frozen_sinks = sum(1 for m in self.node_metadata.values() if m.get("status") == "FROZEN")
        active_mule_rings = sum(1 for m in self.node_metadata.values() if "MULE" in m.get("type", ""))

        return {
            "nodes": nodes_list,
            "links": links_list,
            "total_nodes": len(nodes_list),
            "total_edges": len(links_list),
            "active_mule_rings": active_mule_rings,
            "frozen_sinks_count": frozen_sinks
        }

# Singleton instance
graph_service = GraphService()
