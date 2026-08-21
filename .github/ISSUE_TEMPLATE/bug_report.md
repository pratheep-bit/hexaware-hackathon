---
name: Bug Report
about: Create a report to help us reproduce and fix an issue
title: '[BUG] '
labels: ['bug', 'triage']
assignees: ''
---

## Description
A clear and concise description of what the bug is.

## Steps to Reproduce
1. Start the platform via `./start.sh` or Docker.
2. Send transaction evaluation request to `POST /api/v1/transactions/evaluate` with payload:
   ```json
   {
     "sender_id": "...",
     "receiver_id": "...",
     "amount": 0.0
   }
   ```
3. Observe response / log output.

## Expected Behavior
A clear and concise description of what you expected to happen.

## Actual Behavior
What actually happened (include terminal logs, tracebacks, or HTTP status codes).

## Environment Details
- **OS**: macOS / Linux / Windows
- **Python Version**: 3.11 / 3.12 / 3.14
- **FastAPI / Uvicorn Version**:
- **Deployment Mode**: Local venv / Docker Container

## Additional Context
Add any other context about the problem here (e.g. WebSocket client frames, ISO 20022 parsing logs).
