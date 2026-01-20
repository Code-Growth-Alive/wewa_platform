#!/bin/bash
# Start Celery Beat for Periodic Tasks

echo "Starting Celery Beat..."

cd "$(dirname "$0")/.."

# Activate virtual environment if it exists
if [ -d "env/bin" ]; then
    source env/bin/activate
fi

# Start Celery beat with Django database scheduler
celery -A main beat \
    --loglevel=info \
    --scheduler django_celery_beat.schedulers:DatabaseScheduler \
    --logfile=logs/celery_beat.log \
    --pidfile=logs/celery_beat.pid
