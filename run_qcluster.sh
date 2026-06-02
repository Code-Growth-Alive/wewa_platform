#!/bin/bash
#
# run_qcluster.sh - Run Django-Q cluster with flock locking for cPanel
# Purpose: Prevent multiple qcluster instances from running simultaneously
# Usage: Create cron job: */5 * * * * cd /home/username && ./run_qcluster.sh >> logs/qcluster_cron.log 2>&1
#

set -e

# Configuration
PROJECT_DIR="/home/destin/Projets/wewa_platform"
VENV_ACTIVATE="${PROJECT_DIR}/env/bin/activate"
LOCK_FILE="/tmp/wewa_qcluster.lock"
LOG_DIR="${PROJECT_DIR}/logs"

# Ensure log directory exists
mkdir -p "${LOG_DIR}"

# Function to run qcluster
run_qcluster() {
    cd "${PROJECT_DIR}"
    
    # Activate virtual environment
    if [ -f "${VENV_ACTIVATE}" ]; then
        source "${VENV_ACTIVATE}"
    else
        echo "[ERROR] Virtual environment not found at ${VENV_ACTIVATE}"
        return 1
    fi
    
    # Export environment variables (ensure .env exists with REDIS_HOST, REDIS_PORT, etc.)
    if [ -f "${PROJECT_DIR}/.env" ]; then
        export $(cat "${PROJECT_DIR}/.env" | grep -v '^#' | xargs)
    fi
    
    # Run qcluster with logging
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Starting qcluster process..."
    
    # Run qcluster in background, check if already running
    if pgrep -f "manage.py qcluster" > /dev/null; then
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] qcluster already running, skipping start"
        return 0
    fi
    
    # Start qcluster and wait a moment to check if it stays running
    python manage.py qcluster >> "${LOG_DIR}/qcluster.log" 2>&1 &
    QCLUSTER_PID=$!
    
    sleep 2
    
    # Check if process is still alive
    if ! kill -0 $QCLUSTER_PID 2>/dev/null; then
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] qcluster process died immediately. Check logs."
        return 1
    fi
    
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] qcluster started successfully (PID: $QCLUSTER_PID)"
    return 0
}

# Export the function so it is available to subshells invoked by flock via bash -c
export -f run_qcluster

# Use flock to prevent concurrent execution
# flock: -n (non-blocking), -x (exclusive lock)
# We invoke bash -c to execute the exported function
flock -n -x "${LOCK_FILE}" -c "bash -c run_qcluster" || {
    EXIT_CODE=$?
    if [ $EXIT_CODE -eq 1 ]; then
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] Another qcluster process is already running (lock held)"
    else
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] Error acquiring lock (Exit code: $EXIT_CODE)"
    fi
    exit 0  # Don't fail the cron job
}

exit 0
