from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class TransactionRequest(BaseModel):
    sender_id: str = Field(
        ...,
        description="Sender account VPA or unique UPI ID (ISO 20022 Debtor Account)",
        example="user_rajesh@oksbi"
    )
    receiver_id: str = Field(
        ...,
        description="Receiver account VPA or unique UPI ID (ISO 20022 Creditor Account)",
        example="mule_hub_001@icici"
    )
    amount: float = Field(
        ...,
        gt=0,
        description="Transaction amount in INR (ISO 20022 Instructed Amount)",
        example=49000.0
    )
    sender_name: Optional[str] = Field("Sender", description="Full name of debtor account holder", example="Rajesh V.")
    receiver_name: Optional[str] = Field("Receiver", description="Full name of creditor account holder", example="Mule Hub A")
    channel: Optional[str] = Field("UPI_APP", description="Initiation channel", example="UPI_APP")
    geo_city: Optional[str] = Field("Mumbai", description="Originating geolocation city", example="Mumbai")
    device_id: Optional[str] = Field("DEV_IOS_14", description="Unique device fingerprint hash", example="DEV_IOS_14")
    ip_address: Optional[str] = Field("192.168.1.10", description="Client IP address", example="103.21.14.88")
    historical_avg_amount: Optional[float] = Field(1200.0, description="Debtor 90-day baseline average transfer amount in INR", example=1200.0)
    transactions_last_hour: Optional[int] = Field(1, description="Count of transfers initiated by debtor in rolling 60m window", example=5)
    seconds_since_last_txn: Optional[float] = Field(3600.0, description="Time delta since prior transfer in seconds", example=28.0)
    geo_jump_km: Optional[float] = Field(0.0, description="Geographical distance delta from prior transaction in km", example=420.0)

class RuleScoreDetail(BaseModel):
    rule_name: str = Field(..., description="Behavioral heuristic identifier")
    score: float = Field(..., description="Normalized anomaly score between 0.0 and 1.0")
    triggered: bool = Field(..., description="Whether threshold was exceeded")
    description: str = Field(..., description="Human-readable context rationale")

class EvaluationResponse(BaseModel):
    txn_id: str = Field(..., description="Unique generated transaction tracking reference", example="TXN-A1B2C3D4")
    decision: str = Field(..., description="Autonomous action protocol: ALLOW | STEP_UP | BLOCK", example="BLOCK")
    risk_score: float = Field(..., description="Composite risk probability score [0.0 - 1.0]", example=0.874)
    latency_ms: float = Field(..., description="Total execution latency in milliseconds", example=0.75)
    cosine_similarity: float = Field(..., description="Cosine similarity with nearest fraud campaign [0.0 - 1.0]", example=0.997)
    matched_campaign_id: Optional[str] = Field(None, description="Identifier of matched campaign cluster", example="CAMP-024-MULE-SWARM")
    matched_campaign_name: Optional[str] = Field(None, description="Human-readable campaign title", example="Coordinated Fast-Mule Dispersal (Campaign #024)")
    xai_reason: str = Field(..., description="Explainable AI (XAI) root cause justification", example="High similarity (99.7%) with Campaign #024 & rapid downstream hop")
    triggered_rules: List[RuleScoreDetail] = Field(..., description="Individual breakdown of 5 behavioral heuristics")
    feature_vector: List[float] = Field(..., description="7-Dimensional normalized unit vector embedding")
    sender_status: str = Field("ACTIVE", description="Account security status: ACTIVE | FLAGGED | FROZEN")
    receiver_status: str = Field("ACTIVE", description="Account security status: ACTIVE | FLAGGED | FROZEN")
    network_hop_depth: int = Field(1, description="Calculated graph hop distance to terminal sink node")
    is_sink_path: bool = Field(False, description="Whether trajectory connects to a flagged laundering sink")

class GraphNodeDTO(BaseModel):
    id: str
    label: str
    bank: str
    type: str  # VICTIM, MULE_HOP_1, MULE_HOP_2, SINK, STANDARD
    status: str  # ACTIVE, FLAGGED, FROZEN
    inflow: float
    outflow: float
    risk_tier: str

class GraphLinkDTO(BaseModel):
    source: str
    target: str
    amount: float
    timestamp: str
    decision: str
    risk: float

class GraphTopologyResponse(BaseModel):
    nodes: List[GraphNodeDTO]
    links: List[GraphLinkDTO]
    total_nodes: int
    total_edges: int
    active_mule_rings: int
    frozen_sinks_count: int

class NodeActionRequest(BaseModel):
    reason: Optional[str] = Field("Manual security protocol trigger", description="Justification for account status alteration")

class NodeActionResponse(BaseModel):
    account_id: str
    status: str
    is_frozen: bool
    message: str

class SystemStatsResponse(BaseModel):
    total_transactions: int
    total_volume_inr: float
    intercepted_transactions: int
    intercepted_amount_inr: float
    average_latency_ms: float
    active_campaigns_count: int
    active_mule_nodes_count: int
    frozen_sinks_count: int
