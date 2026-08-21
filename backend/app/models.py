import json
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text
from app.database import Base

class TransactionRecord(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    txn_id = Column(String(64), unique=True, index=True, nullable=False)
    sender_id = Column(String(64), index=True, nullable=False)
    receiver_id = Column(String(64), index=True, nullable=False)
    sender_name = Column(String(100), default="Unknown")
    receiver_name = Column(String(100), default="Unknown")
    amount = Column(Float, nullable=False)
    currency = Column(String(10), default="INR")
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Context features
    device_id = Column(String(64), default="DEV_DEFAULT")
    ip_address = Column(String(45), default="127.0.0.1")
    geo_city = Column(String(50), default="Mumbai")
    channel = Column(String(20), default="UPI_APP")

    # Evaluation results
    risk_score = Column(Float, default=0.0)
    decision = Column(String(20), default="ALLOW") # ALLOW, STEP_UP, BLOCK
    latency_ms = Column(Float, default=0.0)
    triggered_rules = Column(Text, default="[]") # JSON list of rule names
    feature_vector = Column(Text, default="[]") # JSON list of 7 floats
    matched_campaign_id = Column(String(64), nullable=True)
    cosine_similarity = Column(Float, default=0.0)
    xai_reason = Column(String(255), default="Normal transaction profile")

class AccountNode(Base):
    __tablename__ = "account_nodes"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(String(64), unique=True, index=True, nullable=False)
    holder_name = Column(String(100), default="Account Holder")
    bank_name = Column(String(50), default="State Bank of India")
    node_type = Column(String(20), default="STANDARD") # VICTIM, MULE_HOP_1, MULE_HOP_2, SINK, STANDARD
    status = Column(String(20), default="ACTIVE") # ACTIVE, FLAGGED, FROZEN
    risk_tier = Column(String(20), default="LOW") # LOW, MEDIUM, HIGH, CRITICAL
    
    total_inflow = Column(Float, default=0.0)
    total_outflow = Column(Float, default=0.0)
    txn_count = Column(Integer, default=0)
    last_active = Column(DateTime, default=datetime.utcnow)
    is_frozen = Column(Boolean, default=False)
    frozen_at = Column(DateTime, nullable=True)

class FraudCampaign(Base):
    __tablename__ = "fraud_campaigns"

    id = Column(Integer, primary_key=True, index=True)
    campaign_id = Column(String(64), unique=True, index=True, nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(String(255), default="")
    centroid_vector = Column(Text, nullable=False) # JSON list of 7 floats
    detected_at = Column(DateTime, default=datetime.utcnow)
    victim_count = Column(Integer, default=0)
    intercepted_amount = Column(Float, default=0.0)
    is_active = Column(Boolean, default=True)

class IncidentAlert(Base):
    __tablename__ = "incident_alerts"

    id = Column(Integer, primary_key=True, index=True)
    alert_id = Column(String(64), unique=True, index=True, nullable=False)
    txn_id = Column(String(64), nullable=False)
    campaign_id = Column(String(64), nullable=True)
    severity = Column(String(20), default="HIGH") # INFO, WARNING, CRITICAL
    title = Column(String(100), nullable=False)
    description = Column(String(255), nullable=False)
    action_taken = Column(String(50), default="PRE_LOSS_INTERCEPT")
    created_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String(20), default="UNRESOLVED")
