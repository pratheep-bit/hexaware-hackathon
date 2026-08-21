# ADR-0001: In-Memory NetworkX MultiDiGraph for Sub-Millisecond Mule Ring Traversal over Neo4j

* **Status**: Accepted
* **Date**: 2026-08-21
* **Deciders**: Engineering Team

## Context

In-line payment fraud detection engines operating on instant payment rails (UPI, IMPS, FedNow) must evaluate transactions within a strict sub-85ms SLA budget. Coordinated mule dispersal swarms involve money hopping across 2 to 4 intermediate accounts in rapid succession. Detecting these patterns requires traversing multi-hop directed graphs, computing node hop distances, identifying terminal laundering sinks, and isolating subgraphs in real time during the synchronous transaction authorization flow.

Traditional enterprise graph databases such as Neo4j or Amazon Neptune require external network RPC calls (Cypher query serialization, TCP/HTTP network transport roundtrip, and response deserialization), typically incurring 15ms to 50ms of network and query latency per hop.

## Decision

We use an in-memory Python `networkx.MultiDiGraph` maintained directly within the Sentinel engine process (`backend/app/services/graph_service.py`), populated on startup and updated via incoming payment transactions.

All path traversals (`nx.shortest_path`, `nx.single_source_shortest_path_length`), node connectivity checks, and sink freezing operations execute directly in memory with zero inter-process or network roundtrips.

## Consequences

### Positive (Verified from Code & Benchmarks)
* **Sub-Millisecond Execution**: Benchmark tests in [`backend/tests/test_benchmarks.py`](../../backend/tests/test_benchmarks.py) verify that end-to-end evaluation latency across 200 consecutive transactions averages **0.75 ms** ($p50 = 0.75\text{ ms}$, $p95 = 1.42\text{ ms}$, $p99 = 1.89\text{ ms}$), well within the 85ms banking SLA.
* **Direct Mutability & Node Freezing**: Instant node status isolation via `freeze_node()` in $O(1)$ without database locks or transactional overhead.
* **Deterministic BFS Traversal**: Bounded depth search ($k \le 4$) executes in sub-100 microseconds for local subgraphs.

### Negative & Tradeoffs (Verified & Assumed)
* **Single-Process Memory Footprint**: The in-memory graph scales with active nodes and edges within process memory (*verified: current baseline footprint is ~28MB; horizontal multi-node graph partitioning requires an external broadcast/Redis synchronization layer — assumed, not measured at multi-million node scale*).
* **Process Restart Rehydration**: On process restart, the in-memory graph must be rehydrated from the persistent SQL relational store (*verified: rehydration logic executes during `@app.on_event("startup")` in [`backend/app/main.py`](../../backend/app/main.py)*).
