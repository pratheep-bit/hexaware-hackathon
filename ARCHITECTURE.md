# System Architecture & Technical Specification

## FraudGuard AI — Team BRO CODE | Hexaware Hackathon 2026

---

## 1. System Overview & Problem Statement

Coordinated payment fraud (such as digital arrest scams, phishing swarms, and multi-mule layer dispersal) represents the largest vulnerability in modern instant payment networks (UPI, IMPS, FedNow, Pix). Traditional rule engines score transactions in silos, missing the holistic topological pattern.

**FraudGuard AI** delivers an autonomous, real-time fraud defense sentinel that unifies **Behavioral Rule Heuristics**, **7-Signal Vector Cosine Fingerprinting**, and **NetworkX Directed Graph Traversal** to intercept fraudulent transfers before funds leave the banking ecosystem.

---

## 2. Layered Architecture Design

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           1. INGESTION LAYER                                │
│   • REST API (/api/v1/transactions/evaluate)                                │
│   • ISO 20022 Schema Compatibility (pacs.008 / pain.001)                    │
│   • Sub-Millisecond JSON Deserialization & Pydantic Validation              │
└──────────────────────────────────────┬──────────────────────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                          2. SENTINEL ENGINE LAYER                           │
│  ┌───────────────────────┬───────────────────────┬───────────────────────┐  │
│  │   2.1 Rule Engine     │  2.2 Vector Engine    │  2.3 Graph Service    │  │
│  │   • Velocity Bursts   │  • 7-Signal Extractor │  • NetworkX DiGraph   │  │
│  │   • Amount Spikes     │  • L2 Unit Normalizer │  • BFS Path Traversal │  │
│  │   • Nocturnal Drains  │  • NumPy Cosine Math  │  • Sink Node Freeze   │  │
│  └───────────────────────┴───────────────────────┴───────────────────────┘  │
│                                      │                                      │
│                                      ▼                                      │
│                    2.4 Unified Decision Hub (Risk Scoring)                  │
│                    • ALLOW (<0.70) | STEP-UP (0.70-0.84) | BLOCK (≥0.85)    │
│                    • Explainable AI (XAI) Reason Compilation                │
└──────────────────────────────────────┬──────────────────────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                          3. OUTPUT & STREAM LAYER                           │
│   • WebSocket Real-Time Broadcast (/ws/stream)                              │
│   • SQLite / PostgreSQL Transaction Ledger                                  │
│   • Automated Incident Alert Queue                                          │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Core Engine Components

### 3.1 Vector Embedding & Cosine Similarity (`vector_engine.py`)
Each transaction is mapped into a normalized 7-dimensional feature space $\mathbb{R}^7$:
1. $x_1$: Velocity Burst Multiplier ($\text{txns}_{60\text{m}} / \text{baseline}$)
2. $x_2$: Amount Deviation Ratio ($\text{amount} / \mu_{\text{historical}}$)
3. $x_3$: Inverse Time Delta ($1 / \Delta t$)
4. $x_4$: Geographic Jump Distance ($\Delta \text{km} / 500\text{km}$)
5. $x_5$: Outflow Drain Velocity ($\text{outflow} / \text{inflow}$)
6. $x_6$: Multi-Recipient Fan-Out Ratio
7. $x_7$: Downstream Network Hop Depth

The vector is normalized to unit length:
$$\hat{\mathbf{x}} = \frac{\mathbf{x}}{\|\mathbf{x}\|_2}$$

Cosine similarity with active campaign centroid $\mathbf{c}_k$:
$$\text{Sim}(\hat{\mathbf{x}}, \mathbf{c}_k) = \hat{\mathbf{x}} \cdot \mathbf{c}_k$$

### 3.2 NetworkX Graph Traversal (`graph_service.py`)
The payment network is modeled as a directed weighted multigraph $G = (V, E)$ where:
* Vertices $V$ represent account entities with metadata (inflow, outflow, risk tier, status).
* Directed edges $E$ represent individual financial transfers with weights $(amount, timestamp, decision, risk)$.

When an anomaly is flagged:
1. Breadth-First Search (BFS) explores downstream nodes up to depth $k=4$.
2. Sink identification isolates terminal nodes with high in-degree and minimal retention.
3. 1-Click freeze locks the sink node in memory and in the persistent database, rejecting all subsequent inbound/outbound edges.

---

## 4. Regulatory & Privacy Compliance

* **Tokenized Identifiers**: All Account VPAs and UPI IDs are processed as hashed tokens (SHA-256 with bank salt) with zero plaintext PII storage.
* **Vector Anonymity**: Numerical vectors contain pure mathematical velocity and ratio signals, containing zero demographic or personal identifiers.
* **Explainable AI (XAI)**: Every score produces a deterministic rule and vector rationale tree suitable for regulatory audits under RBI and India DPDP Act 2023 guidelines.
