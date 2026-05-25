#!/bin/bash
# Startup script using local .venv
source .venv/bin/activate
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
