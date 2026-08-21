import logging
from typing import Dict, Any
from app.services.graph_service import graph_service

logger = logging.getLogger(__name__)

class StreamConsumerWorker:
    """
    Asynchronous Stream Consumer Worker
    Pulls events from Kafka topic partitions and updates the in-memory NetworkX graph asynchronously.
    """

    def __init__(self, consumer_group: str = "fraudguard-graph-builders"):
        self.consumer_group = consumer_group
        self.processed_count = 0

    def process_message(self, message: Dict[str, Any]) -> bool:
        """
        Consumes event envelope and ingests new edge into NetworkX multigraph.
        """
        payload = message.get("payload", {})
        sender_id = payload.get("sender_id")
        receiver_id = payload.get("receiver_id")
        amount = float(payload.get("amount", 0.0))
        timestamp = payload.get("timestamp", "")
        decision = payload.get("decision", "ALLOW")
        risk = float(payload.get("risk_score", 0.0))

        if not sender_id or not receiver_id:
            logger.error("Invalid message payload missing sender/receiver")
            return False

        # Ingest into NetworkX graph
        graph_service.record_transaction(
            sender_id=sender_id,
            receiver_id=receiver_id,
            amount=amount,
            timestamp_str=timestamp,
            decision=decision,
            risk=risk
        )

        self.processed_count += 1
        logger.info(f"Consumer [{self.consumer_group}] processed txn {payload.get('txn_id')} (Total: {self.processed_count})")
        return True

stream_consumer = StreamConsumerWorker()
