#!/usr/bin/env bash
# Start the FastAPI exporter (:8000) and the React Router workspace (:5173).
set -e
cd "$(dirname "$0")"
[ -d backend/.venv ] || (python3 -m venv backend/.venv && backend/.venv/bin/pip install -q fastapi "uvicorn[standard]" python-docx pydantic pytest httpx)
[ -d web/node_modules ] || (cd web && npm install)
(cd backend && .venv/bin/uvicorn app.main:app --port 8000 --reload) &
trap 'kill 0' EXIT
cd web && npm run dev
