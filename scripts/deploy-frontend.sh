#!/bin/bash

# Stop execution if a command fails
set -euo pipefail

REPOSITORY="$1"
COMMIT="$2"

# Create a temporary directory for the build
BUILD_DIR=$(mktemp -d)

# Remove temporary files when the script finishes
trap 'rm -rf "$BUILD_DIR"' EXIT

# Download the repository at the specified commit
curl -fsSL "https://github.com/$REPOSITORY/archive/$COMMIT.tar.gz" |
  tar -xz --strip-components=1 -C "$BUILD_DIR"

# Install dependencies and build the React frontend
docker run --rm \
  -v "$BUILD_DIR/frontend:/app" \
  -w /app \
  node:24-alpine \
  sh -c "npm ci && npm run build"

# Verify that the frontend was built successfully
test -f "$BUILD_DIR/frontend/dist/index.html"

# Copy the compiled frontend into the Nginx directory
cp -r "$BUILD_DIR/frontend/dist/." /var/www/pokestorage/

# Verify that Nginx is serving the application
curl -fsS http://localhost/ >/dev/null

echo "Frontend deployed successfully"
