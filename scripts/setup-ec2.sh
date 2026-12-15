#!/bin/bash

# Stop execution if a command fails
set -euo pipefail

# Install Docker and Nginx
dnf install -y docker nginx

# Start Docker and enable it on startup
systemctl enable --now docker

# Enable remote management through AWS Systems Manager
systemctl enable --now amazon-ssm-agent

# Create directories for the frontend and backend
mkdir -p /var/www/pokestorage
mkdir -p /opt/pokestorage

# Configure Nginx to serve React and forward API requests
cat >/etc/nginx/nginx.conf <<'EOF'
user nginx;
worker_processes auto;

events {
    worker_connections 1024;
}

http {
    include /etc/nginx/mime.types;

    server {
        listen 80;
        server_name _;

        # Serve the compiled React application
        root /var/www/pokestorage;
        index index.html;

        location / {
            try_files $uri $uri/ /index.html;
        }

        # Forward API requests to FastAPI
        location /api/ {
            proxy_pass http://127.0.0.1:8000;

            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $remote_addr;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
    }
}
EOF

# Temporary page to verify the server is working
echo "<h1>PokeStorage</h1><p>Server running successfully.</p>" \
  >/var/www/pokestorage/index.html

# Validate and start Nginx
nginx -t
systemctl enable --now nginx

echo "EC2 setup completed successfully"
