# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-08-21

### Added
- **Real-Time Payment Fraud Decision Engine**:
  - Sub-millisecond composite risk scoring pipeline (`<1ms` measured average execution latency).
  - 5-Rule Behavioral Anomaly Engine (Velocity Bursts, Amount Deviation Multiplier, Inverse Time Delta, Geo-Jump, Nocturnal Window).
  - 7-Signal Vector Embedding Normalization ($L_2$ Euclidean unit norm) and NumPy Cosine Similarity distance matching against active campaign centroids.
  - NetworkX `MultiDiGraph` multi-hop path analysis, betweenness centrality, and 1-click terminal laundering sink account freezing.
  - WebSocket telemetry broadcasting hub (`/ws/stream`) for real-time incident event dissemination.
- **Enterprise Banking Integrations**:
  - **In-Line Gateway & ISO 20022 Engine**: Financial message parser for ISO `pacs.008.001.10` credit transfers and `pacs.002.001.12` payment status reports with `FRAD` (Fraudulent Origin) rejection status codes.
  - **Gateway Circuit Breaker**: Sub-45ms execution budget guard with fast in-memory fallback rule evaluation on timeout.
  - **gRPC Protocol Buffers**: Formal protobuf definition (`fraudguard.proto`) for low-latency payment switch communication.
  - **Asynchronous Event Streaming**: Kafka event producer partitioned by `hash(debtor_vpa)` with background stream consumer worker for asynchronous graph edge updates.
  - **Core Banking System (CBS) Lien Dispatcher**: Automated `HMAC-SHA256` signed webhook dispatcher for immediate debit hold/lien execution on Finacle/TCS BaNCS core ledgers.
  - **Client-Side SDKs**: Native SDKs in Python (`sdk/python/fraudguard_sdk.py`) with timeout protection and TypeScript (`sdk/typescript/fraudguard-sdk.ts`) with Play Integrity device attestation.
  - **Security & DPDP 2023 Compliance**: India DPDP Act 2023 zero-knowledge PII anonymizer (`pii_hasher.py`), Mutual TLS (`mtls_middleware.py`), and RFC 8785 canonical JSON `SHA-256` sealed incident certificate signer (`audit_signer.py`).
- **User Interface & Operations Portals**:
  - Unified Open-Source Gateway Portal (`frontend/index.html`).
  - Campaign Radar Dashboard (`frontend/campaign_dashboard.html`) with interactive D3.js force-directed NetworkX graph visualization.
  - 3-Phone Live UPI Payment Interception Studio (`frontend/mobile_simulator.html`) with cross-window broadcast synchronization.
- **DevOps & Developer Tooling**:
  - Live synthetic UPI payment traffic and fraud swarm generator CLI (`simulate_stream.py`).
  - Multi-stage container build (`Dockerfile`) and unified service orchestration (`docker-compose.yml`).
  - 1-Click production launch and test execution runner (`start.sh`).
  - Standard Apache 2.0 `LICENSE` file.
  - Centralized `pyproject.toml` with pytest and coverage configurations.
- **Testing & Quality Assurance**:
  - 29 automated test cases across 7 test suites covering unit vectors, graph traversal, REST API endpoints, CBS liens, ISO 20022 messaging, security tokenization, and latency benchmarks.
  - 78.6% measured line coverage enforced via `pytest-cov`.

### Changed
- Reorganized web applications into a dedicated `frontend/` directory, mounted directly at root (`/`) via FastAPI static files.
- Centralized all security secrets and salts into `backend/app/config.py` with environment variable loading and loud validation for production.
- Refactored exception handling across all routes and services to eliminate silent failure blocks and use explicit typed exceptions with structured logging.
- Replaced raw `print()` statements with standard `logging.getLogger(__name__)` handlers.

---

## [0.1.0] - 2026-08-17

### Added
- Initial project scaffolding and proof-of-concept payment fraud detection UI kit.
- Basic FastAPI application structure with SQLite database connectivity.
