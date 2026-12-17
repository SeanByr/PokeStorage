#!/bin/bash

# Stop execution if a command fails
set -euo pipefail

REPOSITORY="$1"
COMMIT="$2"
DB_HOST="$3"

# Create a temporary build directory
BUILD_DIR=$(mktemp -d)

# Remove temporary files after deployment
trap 'rm -rf "$BUILD_DIR"' EXIT

# Download the repository at the specified commit
curl -fsSL "https://github.com/$REPOSITORY/archive/$COMMIT.tar.gz" |
  tar -xz --strip-components=1 -C "$BUILD_DIR"

# Build the FastAPI Docker image
docker build -t pokestorage-backend "$BUILD_DIR/backend"

# Install the AWS SDK if required
if ! python3 -c "import boto3" 2>/dev/null; then
  dnf install -y python3-boto3
fi

# Retrieve the encrypted database password from Parameter Store
POSTGRES_PASSWORD=$(python3 - <<'PYTHON'
import boto3

ssm = boto3.client("ssm", region_name="us-east-1")

response = ssm.get_parameter(
    Name="/pokestorage/db_password",
    WithDecryption=True
)

print(response["Parameter"]["Value"])
PYTHON
)

# Configure the database connection
export POSTGRES_HOST="$DB_HOST"
export POSTGRES_PORT=5432
export POSTGRES_DB=pokestorage_db
export POSTGRES_USER=pokestorage_admin
export POSTGRES_PASSWORD
export PGSSLMODE=require

# Pass the database configuration to Docker
DB_ENV=(
  -e POSTGRES_HOST
  -e POSTGRES_PORT
  -e POSTGRES_DB
  -e POSTGRES_USER
  -e POSTGRES_PASSWORD
  -e PGSSLMODE
)

# Apply outstanding database migrations
docker run --rm \
  "${DB_ENV[@]}" \
  pokestorage-backend \
  alembic upgrade head

# Remove the previous backend container if it exists
docker rm -f pokestorage-backend 2>/dev/null || true

# Start the updated backend container
docker run -d \
  -e COOKIE_SECURE=false \
  --name pokestorage-backend \
  --restart unless-stopped \
  -p 127.0.0.1:8000:8000 \
  "${DB_ENV[@]}" \
  pokestorage-backend

# Wait for FastAPI to finish starting
curl -fsS --retry 15 --retry-delay 2 --retry-all-errors \
  http://127.0.0.1:8000/api/health

echo "Backend deployed successfully"
