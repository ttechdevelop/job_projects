#!/bin/sh

set -e

echo "Starting Nginx in background..."

nginx -g 'daemon off;' &

cd /app/backend

echo "Starting Gunicorn in foreground..."

exec gunicorn --workers 1 --bind 127.0.0.1:8000 app:app
