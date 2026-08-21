import os
import json
import logging
from datetime import datetime, timezone
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.database import engine, Base, SessionLocal
from app.models import TransactionRecord, AccountNode, FraudCampaign, IncidentAlert
from app.routes.fraud_routes import router as fraud_router
from app.routes.integration_routes import router as integration_router
from app.services.vector_engine import vector_engine

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger(__name__)

# Initialize database schema
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="FraudGuard AI — Real-Time Payment Sentinel API",
    description="Enterprise Real-Time Payment Fraud Prevention Platform with NetworkX Graph Traversal, 7-Signal Vector Cosine Math, ISO 20022 Engine & Core Banking Lien Dispatcher",
    version="2.4.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register Core & Integration Routes
app.include_router(fraud_router)
app.include_router(integration_router)

@app.get("/api/health")
def health_check():
    return {
        "status": "online",
        "app": "FraudGuard AI Sentinel Engine",
        "version": "2.4.0",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "active_integrations": ["ISO_20022", "KAFKA_STREAMING", "CBS_LIEN_DISPATCHER", "DPDP_PII_HASHER", "AUDIT_SIGNER"]
    }

# Mount Frontend static application at root
frontend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "frontend"))
if os.path.exists(frontend_dir):
    app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")

@app.on_event("startup")
def seed_database():
    db = SessionLocal()
    try:
        # 1. Seed Baseline Fraud Campaigns
        if db.query(FraudCampaign).count() == 0:
            campaigns = [
                FraudCampaign(
                    campaign_id="CAMP-024-MULE-SWARM",
                    name="Coordinated Fast-Mule Dispersal (Campaign #024)",
                    description="Multi-victim phishing swarm funneling to rapid offshore sink",
                    centroid_vector=json.dumps([0.92, 0.88, 0.95, 0.82, 0.94, 0.78, 0.85]),
                    victim_count=5,
                    intercepted_amount=245000.0,
                    is_active=True
                ),
                FraudCampaign(
                    campaign_id="CAMP-019-NIGHT-SIPHON",
                    name="Nocturnal High-Value Siphon Ring",
                    description="Dormant account takeover during off-hours with instant liquidation",
                    centroid_vector=json.dumps([0.45, 0.96, 0.35, 0.90, 0.98, 0.30, 0.70]),
                    victim_count=3,
                    intercepted_amount=195000.0,
                    is_active=True
                ),
                FraudCampaign(
                    campaign_id="CAMP-031-CIRCULAR-WASH",
                    name="Circular Ring Laundering Pattern",
                    description="Layered micro-transfers hopping across 3+ intermediate mule accounts",
                    centroid_vector=json.dumps([0.85, 0.60, 0.90, 0.40, 0.80, 0.95, 0.95]),
                    victim_count=2,
                    intercepted_amount=148000.0,
                    is_active=True
                )
            ]
            db.add_all(campaigns)
            db.commit()
            logger.info("Seeded baseline fraud campaigns into database.")

        # 2. Seed Baseline Account Nodes
        if db.query(AccountNode).count() == 0:
            nodes = [
                AccountNode(
                    account_id="VICTIM_RAJESH_01",
                    holder_name="Rajesh V. (Target)",
                    bank_name="HDFC Bank",
                    node_type="VICTIM",
                    status="ACTIVE",
                    risk_tier="CRITICAL",
                    total_inflow=120000.0,
                    total_outflow=49000.0
                ),
                AccountNode(
                    account_id="MULE_LAYER1_001",
                    holder_name="Mule Hub A (Karan M.)",
                    bank_name="State Bank of India",
                    node_type="MULE_HOP_1",
                    status="FLAGGED",
                    risk_tier="CRITICAL",
                    total_inflow=146500.0,
                    total_outflow=145000.0
                ),
                AccountNode(
                    account_id="MULE_LAYER2_002",
                    holder_name="Mule Layer B (Vikram T.)",
                    bank_name="Kotak Mahindra Bank",
                    node_type="MULE_HOP_2",
                    status="FLAGGED",
                    risk_tier="CRITICAL",
                    total_inflow=145000.0,
                    total_outflow=144200.0
                ),
                AccountNode(
                    account_id="FOREIGN_SINK_99",
                    holder_name="Offshore Terminal Sink",
                    bank_name="Overseas Crypto Gateway",
                    node_type="SINK",
                    status="ACTIVE",
                    risk_tier="CRITICAL",
                    total_inflow=480000.0,
                    total_outflow=0.0
                )
            ]
            db.add_all(nodes)
            db.commit()
            logger.info("Seeded initial account nodes into database.")

    finally:
        db.close()
