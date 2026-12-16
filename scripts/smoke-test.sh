#!/bin/bash

# Stop execution if a test fails
set -euo pipefail

echo "Running smoke tests..."

# Verify the frontend is being served
curl -fsS http://localhost/ | grep -q 'id="root"'
echo "Frontend test passed"

# Verify Nginx can communicate with FastAPI
curl -fsS http://localhost/api/health |
  python3 -c 'import json, sys; sys.exit(json.load(sys.stdin).get("status") != "ok")'

echo "Backend test passed"

# Verify database connectivity through Alembic
docker exec pokestorage-backend alembic current

echo "Database connection test passed"

echo "All smoke tests passed"
