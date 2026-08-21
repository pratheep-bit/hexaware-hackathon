# Enterprise Banking Integration Guide

## FraudGuard AI Sentinel Platform

This document outlines the **5 Core Enterprise Integration Architectures** implemented in FraudGuard AI, providing technical specifications, protocols, and code examples for integration with core banking systems, payment switches, and mobile applications.

---

## 1. Synchronous In-Line Payment Gateway Integration (The <85ms SLA Path)

Positioned directly between the bank payment switch and the core authorization engine.

```
[ UPI / Switch ] ──( gRPC / HTTP/2 )──▶ [ FraudGuard In-Line Gateway ]
                                               │
                                               ├──▶ Circuit Breaker (<45ms Guard)
                                               ├──▶ ISO 20022 Engine (pacs.008 -> pacs.002)
                                               └──▶ Unified Decision Hub (<1ms)
```

### gRPC Protocol Buffers Definition (`fraudguard.proto`)
Located in [`backend/app/integrations/gateway/fraudguard.proto`](file:///Users/pratheepselvam/Documents/hexaware-hackathon/backend/app/integrations/gateway/fraudguard.proto):
```protobuf
service PaymentFraudSentinel {
  rpc EvaluateTransaction (TransactionEvaluationRequest) returns (TransactionEvaluationResponse);
  rpc FreezeAccountNode (AccountFreezeRequest) returns (AccountFreezeResponse);
  rpc StreamTelemetry (TelemetryStreamRequest) returns (stream TelemetryEvent);
}
```

### ISO 20022 pacs.008 & pacs.002 Endpoint
* **Endpoint**: `POST /api/v1/integrations/iso20022/evaluate`
* **Request**: Standard ISO 20022 `pacs.008.001.10` XML / JSON.
* **Response**: ISO 20022 `pacs.002.001.12` with reject code **`FRAD` (Fraudulent Origin)** when intercepted.

---

## 2. Asynchronous Event Streaming & Kafka Sharding

Handles continuous multi-million TPS event ingestion without impacting the synchronous payment path.

```
[ Payment Stream ] ──▶ [ Kafka Topic: upi.txns.v1 ] (Sharded by hash(debtor_vpa))
                              │
                              ├──▶ Partition 0..15 (Chronological per-account ordering)
                              └──▶ [ Stream Consumer ] ──▶ Updates NetworkX Graph
```

* **Module**: [`backend/app/integrations/streaming/kafka_producer.py`](file:///Users/pratheepselvam/Documents/hexaware-hackathon/backend/app/integrations/streaming/kafka_producer.py)
* **Ordering Guarantee**: Partition calculation: `hash(debtor_account) % 16` guarantees all transactions for any single debtor land on the same consumer thread in exact sequence.

---

## 3. Core Banking System (CBS) Automated Lien Dispatcher

Automatically places debit liens on downstream mule accounts when fraud is blocked.

```
[ Fraud Intercepted ] ──▶ [ CBS Lien Dispatcher ]
                                │ (HMAC-SHA256 Signed Webhook)
                                ▼
         [ Core Banking System (Finacle / TCS BaNCS) ]
         └─▶ Action: DEBIT_BLOCK_PRE_LOSS on Mule Account
```

* **Module**: [`backend/app/integrations/cbs/lien_dispatcher.py`](file:///Users/pratheepselvam/Documents/hexaware-hackathon/backend/app/integrations/cbs/lien_dispatcher.py)
* **Endpoint**: `POST /api/v1/integrations/cbs/dispatch_lien`
* **Signature**: Cryptographic `HMAC-SHA256` payload verification header to prevent spoofed hold requests.

---

## 4. Client-Side Mobile & Backend SDKs

Native SDKs for mobile applications and backend microservices.

### Python SDK (`sdk/python/fraudguard_sdk.py`)
```python
from fraudguard_sdk import FraudGuardClient

client = FraudGuardClient(endpoint_url="http://localhost:8088", timeout=0.5)

decision = client.evaluate_payment(
    sender_id="user_rajesh@oksbi",
    receiver_id="mule_hub_001@icici",
    amount=49000.0,
    historical_avg_amount=1200.0,
    transactions_last_hour=5
)

if decision["decision"] == "BLOCK":
    print("Pre-Loss Fraud Blocked:", decision["xai_reason"])
```

### TypeScript / JavaScript SDK (`sdk/typescript/fraudguard-sdk.ts`)
```typescript
import { FraudGuardSDK } from './fraudguard-sdk';

const sdk = new FraudGuardSDK({ endpointUrl: 'http://localhost:8088' });

const result = await sdk.evaluatePayment({
  sender_id: 'user_rajesh@oksbi',
  receiver_id: 'mule_hub_001@icici',
  amount: 49000,
});
```

---

## 5. Security, mTLS & DPDP/RBI Cryptographic Audit Signer

Zero-Knowledge privacy protection and unalterable legal audit proof.

### DPDP Act 2023 PII Anonymizer (`pii_hasher.py`)
* Converts `rajesh.varma@oksbi` -> `TOKEN_A1B2C3D4@oksbi` (preserves bank routing handle, anonymizes user identity).
* Masks personal names: `Rajesh Varma` -> `R****h V.`

### Cryptographic Incident Certificate (`audit_signer.py`)
* **Endpoint**: `POST /api/v1/integrations/audit/certificate`
* **Output**: RFC 8785 Canonical JSON with SHA-256 seal for cyber crime and regulatory reporting.
