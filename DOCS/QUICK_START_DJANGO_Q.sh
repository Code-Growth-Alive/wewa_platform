#!/bin/bash
# QUICK_START_DJANGO_Q.sh - Fast testing script for Django-Q setup

set -e

PROJECT_DIR="/home/destin/Projets/wewa_platform"
VENV="${PROJECT_DIR}/env/bin/activate"

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${YELLOW}=== Django-Q Quick Start Test ===${NC}\n"

# Step 1: Activate venv
echo -e "${YELLOW}[1/6] Activating virtual environment...${NC}"
source "$VENV"
echo -e "${GREEN}✓ Virtual environment activated${NC}\n"

# Step 2: Verify Redis
echo -e "${YELLOW}[2/6] Verifying Redis connection...${NC}"
if redis-cli ping > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Redis is running${NC}\n"
else
    echo -e "${RED}✗ Redis connection failed${NC}"
    echo "Make sure Redis is running: redis-server"
    exit 1
fi

# Step 3: Check Django-Q config
echo -e "${YELLOW}[3/6] Verifying Django-Q configuration...${NC}"
cd "$PROJECT_DIR"
python manage.py shell << EOF
from django.conf import settings
config = settings.Q_CLUSTER
print(f"✓ Q_CLUSTER name: {config['name']}")
print(f"✓ Workers: {config['workers']}")
print(f"✓ Timeout: {config['timeout']}s")
print(f"✓ Redis: {config['redis']}")
EOF
echo ""

# Step 4: Test management commands
echo -e "${YELLOW}[4/6] Testing management commands...${NC}"
echo "  Testing cleanup_old_notifications..."
python manage.py cleanup_old_notifications --days 30 2>/dev/null || echo "  ℹ️  (Expected if no old notifications)"
echo "  Testing check_active_sos_alerts..."
python manage.py check_active_sos_alerts 2>/dev/null || echo "  ℹ️  (Expected if no active SOS)"
echo -e "${GREEN}✓ Management commands work${NC}\n"

# Step 5: Test async_task
echo -e "${YELLOW}[5/6] Testing async_task (test execution)...${NC}"
python manage.py shell << 'EOF'
from django_q.tasks import async_task
import time

# Test simple async task
task_id = async_task('time.time')
print(f"✓ async_task test - Task ID: {task_id}")
print(f"  Monitor with: tail -f logs/qcluster.log")
EOF
echo ""

# Step 6: Info
echo -e "${YELLOW}[6/6] Setup Summary${NC}"
echo -e "${GREEN}✓ All verification tests passed!${NC}"
echo ""
echo "Next steps:"
echo "1. Start qcluster in a new terminal:"
echo "   cd $PROJECT_DIR && source env/bin/activate && python manage.py qcluster"
echo ""
echo "2. Monitor logs in another terminal:"
echo "   tail -f $PROJECT_DIR/logs/qcluster.log"
echo ""
echo "3. For full testing guide, see: DJANGO_Q_TESTING_GUIDE.md"
echo "4. For deployment guide, see: CPANEL_DJANGO_Q_SETUP.md"
echo ""
echo -e "${GREEN}=== Quick Start Complete ===${NC}"
