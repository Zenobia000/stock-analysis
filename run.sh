#!/bin/bash
# Dev: launch both backend (FastAPI) and frontend (Vite) concurrently.
# Usage: ./run.sh
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

# Kill any leftover dev processes
pkill -f "uvicorn api.main" 2>/dev/null || true
pkill -f "vite" 2>/dev/null || true
sleep 1

# Activate Python env
source .venv/bin/activate

# Start backend (PYTHONPATH points at apps/ so `import api.*` resolves)
echo "[run.sh] Starting FastAPI on :8000…"
mkdir -p logs
(
  cd apps
  PYTHONPATH=. uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
) > logs/api.log 2>&1 &
API_PID=$!

# Start frontend
echo "[run.sh] Starting Vite on :5180…"
(
  cd apps/web
  npm run dev
) > logs/web.log 2>&1 &
WEB_PID=$!

echo "[run.sh] API pid=$API_PID  Web pid=$WEB_PID"
echo "[run.sh] Open http://localhost:5180/"
echo "[run.sh] Ctrl+C to stop."

cleanup() {
  echo
  echo "[run.sh] Stopping…"
  kill -TERM $API_PID $WEB_PID 2>/dev/null || true
  wait 2>/dev/null || true
}
trap cleanup EXIT INT TERM

wait
