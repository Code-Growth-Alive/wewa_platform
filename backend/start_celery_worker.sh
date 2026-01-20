#!/bin/bash
# Start Celery Worker for Wewa Platform

echo "Starting Celery Worker..."

cd "$(dirname "$0")/.."

# Activate virtual environment if it exists
if [ -d "env/bin" ]; then
    source env/bin/activate
fi

# Start Celery worker with appropriate settings
celery -A main worker \
    --loglevel=info \
    --concurrency=4 \
    --max-tasks-per-child=100 \
    --logfile=logs/celery_worker.log \
    --pidfile=logs/celery_worker.pid
