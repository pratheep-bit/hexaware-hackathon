#!/usr/bin/env bash
# ==============================================================================
# FraudGuard AI — Production Startup Script
# Autonomous Real-Time Payment Fraud Prevention Platform
# ==============================================================================

set -e

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$DIR"

echo "========================================================================"
echo "  STARTING FRAUDGUARD AI — REAL-TIME PAYMENT SENTINEL PLATFORM"
echo "========================================================================"

# 1. Environment & Venv check
if [ ! -d "backend/venv" ]; then
    echo "--> [1/4] Creating Python virtual environment..."
    python3 -m venv backend/venv
    backend/venv/bin/pip install --upgrade pip
    backend/venv/bin/pip install -r backend/requirements.txt websockets wsproto
fi

# 2. Run Automated Pytest Suite
echo "--> [2/4] Running automated test suite & latency benchmarks (29 Tests)..."
PYTHONPATH=backend backend/venv/bin/pytest backend/tests/ -q --tb=short

# 3. Kill stale processes on 8088 and 8080 if any
echo "--> [3/4] Checking ports 8088 and 8080..."
lsof -ti :8088 | xargs kill -9 2>/dev/null || true
lsof -ti :8080 | xargs kill -9 2>/dev/null || true

# 4. Start Servers
echo "--> [4/4] Launching FastAPI Sentinel Engine & Unified Frontend..."
PYTHONPATH=backend backend/venv/bin/python3 -m uvicorn app.main:app --port 8088 --host 0.0.0.0 &
python3 -m http.server 8080 --directory frontend --bind 0.0.0.0 &

sleep 2

echo ""
echo "========================================================================"
echo "  FRAUDGUARD AI SERVICES ARE ONLINE AND OPERATIONAL"
echo "========================================================================"
echo "  Main Hub:             http://localhost:8088/ (or http://localhost:8080/)"
echo "  Campaign Radar:       http://localhost:8088/campaign_dashboard.html"
echo "  Payment Simulator:    http://localhost:8088/mobile_simulator.html"
echo "  Interactive API Docs: http://localhost:8088/docs"
echo "  Integration Specs:    INTEGRATIONS.md"
echo "========================================================================"
echo "  To stream continuous live UPI transactions, run in another terminal:"
echo "  python3 simulate_stream.py"
echo "========================================================================"
