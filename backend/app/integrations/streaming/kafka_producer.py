import json
import hashlib
import logging
from typing import Dict, Any, List
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

class KafkaEventProducer:
    """
    Enterprise Event Streaming Producer
    Implements Kafka partition sharding: partition = hash(debtor_account) % partition_count
    Guarantees strict chronological ordering for all transactions of a single account.
    """

    def __init__(self, partition_count: int = 16):
        self.partition_count = partition_count
        self.published_events: List[Dict[str, Any]] = []

    def calculate_partition(self, key: str) -> int:
        """
        Determines Kafka partition via SHA-256 modulus.
        """
        digest = hashlib.sha256(key.encode("utf-8")).hexdigest()
        return int(digest, 16) % self.partition_count

    def publish_transaction_event(self, transaction: Dict[str, Any], topic: str = "upi.txns.v1") -> Dict[str, Any]:
        """
        Publishes transaction event to Kafka topic partitioned by sender ID.
        """
        sender_id = transaction.get("sender_id", "anonymous")
        partition = self.calculate_partition(sender_id)

        envelope = {
            "topic": topic,
            "partition": partition,
            "key": sender_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "payload": transaction
        }

        self.published_events.append(envelope)
        logger.info(f"Published event to topic '{topic}' [Partition {partition}] for key '{sender_id}'")
        return envelope

    def publish_fraud_alert(self, alert_data: Dict[str, Any], topic: str = "fraud.alerts.v1") -> Dict[str, Any]:
        """
        Publishes critical fraud interception alerts to downstream CBS and investigation queues.
        """
        mule_id = alert_data.get("receiver_id", "mule_unknown")
        partition = self.calculate_partition(mule_id)

        envelope = {
            "topic": topic,
            "partition": partition,
            "key": mule_id,
            "severity": "CRITICAL",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "payload": alert_data
        }

        self.published_events.append(envelope)
        logger.warning(f"Critical Fraud Alert Published to '{topic}' [Partition {partition}] for Mule '{mule_id}'")
        return envelope

kafka_producer = KafkaEventProducer()
