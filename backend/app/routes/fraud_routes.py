import json
import uuid
import logging
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)

from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from sqlalchemy import desc, func

from app.database import get_db
from app.models import TransactionRecord, AccountNode, FraudCampaign, IncidentAlert
from app.schemas import (
    TransactionRequest,
    EvaluationResponse,
    GraphTopologyResponse,
    NodeActionRequest,
    NodeActionResponse,
    SystemStatsResponse
)
from app.services.decision_engine import decision_engine
from app.services.graph_service import graph_service
from app.services.vector_engine import vector_engine
from app.services.websocket_manager import ws_manager

router = APIRouter(tags=["Fraud Prevention Sentinel"])

# =========================================================================
# 1. EVALUATION ENDPOINT (Inline Sub-Second Execution)
# =========================================================================
@router.post("/api/v1/transactions/evaluate", response_model=EvaluationResponse)
async def evaluate_transaction(req: TransactionRequest, db: Session = Depends(get_db)):
    """
    Synchronous Inline Evaluation API:
    Executes 5 behavioral rules, 7-signal vector cosine similarity, and NetworkX graph analysis in <50ms.
    """
    txn_id = f"TXN-{uuid.uuid4().hex[:8].upper()}"
    payload = req.model_dump()
    payload["txn_id"] = txn_id

    # Run decision engine
    result = decision_engine.evaluate(payload)

    # Persist to database
    record = TransactionRecord(
        txn_id=result["txn_id"],
        sender_id=req.sender_id,
        receiver_id=req.receiver_id,
        sender_name=req.sender_name or "Sender",
        receiver_name=req.receiver_name or "Receiver",
        amount=req.amount,
        channel=req.channel,
        geo_city=req.geo_city,
        device_id=req.device_id,
        ip_address=req.ip_address,
        risk_score=result["risk_score"],
        decision=result["decision"],
        latency_ms=result["latency_ms"],
        triggered_rules=json.dumps([r["rule_name"] for r in result["triggered_rules"] if r["triggered"]]),
        feature_vector=json.dumps(result["feature_vector"]),
        matched_campaign_id=result["matched_campaign_id"],
        cosine_similarity=result["cosine_similarity"],
        xai_reason=result["xai_reason"]
    )
    db.add(record)

    # If Blocked or Step-Up on known campaign, create alert
    if result["decision"] in ("BLOCK", "STEP_UP"):
        alert = IncidentAlert(
            alert_id=f"ALT-{uuid.uuid4().hex[:6].upper()}",
            txn_id=result["txn_id"],
            campaign_id=result["matched_campaign_id"],
            severity="CRITICAL" if result["decision"] == "BLOCK" else "WARNING",
            title=f"Pre-Loss Intercept: {result['decision']}",
            description=result["xai_reason"],
            action_taken="PRE_LOSS_INTERCEPT" if result["decision"] == "BLOCK" else "STEP_UP_CHALLENGE"
        )
        db.add(alert)

    db.commit()

    # Broadcast event via WebSocket to all connected UI clients
    event_payload = {
        "event_type": "TRANSACTION_EVALUATED",
        "data": {
            "txn_id": result["txn_id"],
            "sender_name": req.sender_name or req.sender_id,
            "receiver_name": req.receiver_name or req.receiver_id,
            "sender_id": req.sender_id,
            "receiver_id": req.receiver_id,
            "amount": req.amount,
            "decision": result["decision"],
            "risk_score": result["risk_score"],
            "latency_ms": result["latency_ms"],
            "cosine_similarity": result["cosine_similarity"],
            "xai_reason": result["xai_reason"],
            "matched_campaign_name": result["matched_campaign_name"],
            "timestamp": datetime.utcnow().strftime("%H:%M:%S")
        }
    }
    await ws_manager.broadcast(event_payload)

    return result

# =========================================================================
# 2. RECENT TRANSACTIONS FEED
# =========================================================================
@router.get("/api/v1/transactions/feed")
def get_transaction_feed(limit: int = 20, db: Session = Depends(get_db)):
    txns = db.query(TransactionRecord).order_by(desc(TransactionRecord.timestamp)).limit(limit).all()
    feed = []
    for t in txns:
        feed.append({
            "txn_id": t.txn_id,
            "sender_id": t.sender_id,
            "receiver_id": t.receiver_id,
            "sender_name": t.sender_name,
            "receiver_name": t.receiver_name,
            "amount": t.amount,
            "risk_score": t.risk_score,
            "decision": t.decision,
            "latency_ms": t.latency_ms,
            "cosine_similarity": t.cosine_similarity,
            "xai_reason": t.xai_reason,
            "timestamp": t.timestamp.isoformat()
        })
    return {"feed": feed, "count": len(feed)}

# =========================================================================
# 3. LIVE NETWORKX GRAPH TOPOLOGY
# =========================================================================
@router.get("/api/v1/graph/topology", response_model=GraphTopologyResponse)
def get_graph_topology():
    return graph_service.get_topology()

# =========================================================================
# 4. NODE ACTIONS (FREEZE / UNFREEZE)
# =========================================================================
@router.post("/api/v1/nodes/{account_id}/freeze", response_model=NodeActionResponse)
async def freeze_account_node(account_id: str, req: NodeActionRequest = None, db: Session = Depends(get_db)):
    success, msg = graph_service.freeze_node(account_id)
    if not success:
        raise HTTPException(status_code=404, detail=msg)

    # Update in DB
    node = db.query(AccountNode).filter(AccountNode.account_id == account_id).first()
    if node:
        node.status = "FROZEN"
        node.is_frozen = True
        node.frozen_at = datetime.utcnow()
        db.commit()

    # Broadcast freeze event
    await ws_manager.broadcast({
        "event_type": "NODE_FROZEN",
        "data": {
            "account_id": account_id,
            "status": "FROZEN",
            "message": msg,
            "timestamp": datetime.utcnow().strftime("%H:%M:%S")
        }
    })

    return {
        "account_id": account_id,
        "status": "FROZEN",
        "is_frozen": True,
        "message": msg
    }

@router.post("/api/v1/nodes/{account_id}/unfreeze", response_model=NodeActionResponse)
async def unfreeze_account_node(account_id: str, db: Session = Depends(get_db)):
    success, msg = graph_service.unfreeze_node(account_id)
    if not success:
        raise HTTPException(status_code=404, detail=msg)

    node = db.query(AccountNode).filter(AccountNode.account_id == account_id).first()
    if node:
        node.status = "ACTIVE"
        node.is_frozen = False
        db.commit()

    await ws_manager.broadcast({
        "event_type": "NODE_UNFROZEN",
        "data": {
            "account_id": account_id,
            "status": "ACTIVE",
            "message": msg
        }
    })

    return {
        "account_id": account_id,
        "status": "ACTIVE",
        "is_frozen": False,
        "message": msg
    }

# =========================================================================
# 5. ACTIVE CAMPAIGNS
# =========================================================================
@router.get("/api/v1/campaigns")
def get_campaigns(db: Session = Depends(get_db)):
    campaigns = db.query(FraudCampaign).filter(FraudCampaign.is_active == True).all()
    results = []
    for c in campaigns:
        results.append({
            "campaign_id": c.campaign_id,
            "name": c.name,
            "description": c.description,
            "centroid_vector": json.loads(c.centroid_vector),
            "victim_count": c.victim_count,
            "intercepted_amount": c.intercepted_amount
        })
    return {"campaigns": results}

# =========================================================================
# 6. SYSTEM AGGREGATE STATS
# =========================================================================
@router.get("/api/v1/stats", response_model=SystemStatsResponse)
def get_system_stats(db: Session = Depends(get_db)):
    total_txns = db.query(TransactionRecord).count()
    total_vol = db.query(func.sum(TransactionRecord.amount)).scalar() or 0.0
    blocked_txns = db.query(TransactionRecord).filter(TransactionRecord.decision == "BLOCK").count()
    blocked_amt = db.query(func.sum(TransactionRecord.amount)).filter(TransactionRecord.decision == "BLOCK").scalar() or 0.0
    avg_lat = db.query(func.avg(TransactionRecord.latency_ms)).scalar() or 34.5

    top = graph_service.get_topology()

    return {
        "total_transactions": total_txns,
        "total_volume_inr": round(float(total_vol), 2),
        "intercepted_transactions": blocked_txns,
        "intercepted_amount_inr": round(float(blocked_amt), 2),
        "average_latency_ms": round(float(avg_lat), 2),
        "active_campaigns_count": len(vector_engine.campaigns),
        "active_mule_nodes_count": top["active_mule_rings"],
        "frozen_sinks_count": top["frozen_sinks_count"]
    }

# =========================================================================
# 7. WEBSOCKET REAL-TIME STREAM
# =========================================================================
@router.websocket("/ws/stream")
async def websocket_stream_endpoint(websocket: WebSocket):
    await ws_manager.connect(websocket)
    try:
        # Send initial welcome payload and system state
        await websocket.send_text(json.dumps({
            "event_type": "CONNECTION_ESTABLISHED",
            "message": "Connected to FraudGuard AI Real-Time Sentinel Stream",
            "server_time": datetime.now(timezone.utc).isoformat()
        }))
        while True:
            # Keep connection open & handle incoming client messages (e.g. ping)
            data = await websocket.receive_text()
            try:
                msg = json.loads(data)
                if msg.get("action") == "PING":
                    await websocket.send_text(json.dumps({"event_type": "PONG"}))
            except (json.JSONDecodeError, UnicodeDecodeError) as e:
                logger.warning(f"Malformed WebSocket client frame ignored: {e}")
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
