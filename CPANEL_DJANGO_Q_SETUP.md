# Django-Q Setup for cPanel Shared Hosting

## Overview
This document describes the complete setup for running Django-Q with cPanel cron jobs instead of Celery. This is optimized for shared hosting environments with limited process capabilities.

## Prerequisites
- cPanel hosting account
- Redis available at `127.0.0.1:6379`
- Python 3.8+ virtualenv
- SSH access to cPanel

## Environment Configuration

### Set environment variables in `.env`:

```bash
# Redis Configuration
REDIS_HOST=127.0.0.1
REDIS_PORT=6379
REDIS_PASSWORD=  # Leave empty if no password
REDIS_DB=0

# Django Settings
DEBUG=False
SECRET_KEY=your-production-secret-key
ALLOWED_HOSTS=your-domain.com,www.your-domain.com

# Django-Q Settings
Q_CLUSTER_WORKERS=1  # Always 1 for cPanel
```

## 1. Main qcluster Entry Point Script

Create this shell script at: `/home/username/run_qcluster.sh`

```bash
#!/bin/bash

# Django-Q qcluster runner with flock locking for cPanel
# This prevents multiple concurrent worker instances

PROJECT_DIR="/home/username/project_path"
VENV_PYTHON="/home/username/venv/bin/python"
LOCK_FILE="/tmp/wewa_qcluster.lock"
LOG_FILE="/home/username/logs/qcluster.log"

# Ensure log directory exists
mkdir -p "$(dirname "$LOG_FILE")"

# Use flock to prevent concurrent execution
# -n: non-blocking, exits immediately if lock cannot be acquired
/usr/bin/flock -n "$LOCK_FILE" sh -c "
    cd '$PROJECT_DIR'
    '$VENV_PYTHON' manage.py qcluster >> '$LOG_FILE' 2>&1
"

# Exit code 0 = lock acquired and command ran
# Exit code 1 = lock was already held (another instance is running)
```

### Make the script executable:
```bash
chmod +x /home/username/run_qcluster.sh
```

## 2. cPanel Cron Job Configuration

### Access cPanel → Cron Jobs
Add these cron jobs:

### A. Main Django-Q Cluster (runs continuously)
**Time:** Every minute  
**Command:**
```bash
/home/username/run_qcluster.sh
```

This keeps the qcluster running. If it crashes, it restarts within 1 minute. The flock ensures no duplicates.

### B. Cleanup Old Notifications (daily)
**Time:** Daily at 2:00 AM  
**Command:**
```bash
/usr/bin/flock -n /tmp/cleanup_notifications.lock /home/username/venv/bin/python /home/username/project_path/manage.py cleanup_old_notifications >> /home/username/logs/cleanup.log 2>&1
```

### C. Check Active SOS Alerts (every 5 minutes)
**Time:** Every 5 minutes  
**Command:**
```bash
/usr/bin/flock -n /tmp/check_sos.lock /home/username/venv/bin/python /home/username/project_path/manage.py check_active_sos_alerts >> /home/username/logs/sos_check.log 2>&1
```

### D. FlexPay Payment Verification (every 10 minutes)
**Time:** Every 10 minutes  
**Command:**
```bash
/usr/bin/flock -n /tmp/flexpay_verify.lock /home/username/venv/bin/python /home/username/project_path/manage.py verify_flexpay_payments >> /home/username/logs/flexpay.log 2>&1
```

### E. Archive Data (every 48 hours)
**Time:** Daily at 3:00 AM  
**Command:**
```bash
/usr/bin/flock -n /tmp/archive_data.lock /home/username/venv/bin/python /home/username/project_path/manage.py archive_important_data >> /home/username/logs/archive.log 2>&1
```

## 3. Management Commands

Create management command files for cron-triggered tasks:

### File: `notifications/management/commands/cleanup_old_notifications.py`

```python
from django.core.management.base import BaseCommand
from notifications.tasks import cleanup_old_notifications
import logging

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Cleanup old read notifications (older than 30 days)'

    def handle(self, *args, **options):
        try:
            deleted_count = cleanup_old_notifications()
            self.stdout.write(
                self.style.SUCCESS(f'Successfully cleaned up {deleted_count} old notifications')
            )
        except Exception as e:
            logger.error(f"Error running cleanup_old_notifications: {e}")
            self.stdout.write(
                self.style.ERROR(f'Error: {e}')
            )
```

### File: `notifications/management/commands/check_active_sos_alerts.py`

```python
from django.core.management.base import BaseCommand
from notifications.tasks import check_active_sos_alerts
import logging

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Check for SOS alerts that have been active too long'

    def handle(self, *args, **options):
        try:
            count = check_active_sos_alerts()
            self.stdout.write(
                self.style.SUCCESS(f'Checked SOS alerts. Reminders sent: {count}')
            )
        except Exception as e:
            logger.error(f"Error running check_active_sos_alerts: {e}")
            self.stdout.write(
                self.style.ERROR(f'Error: {e}')
            )
```

### File: `payments/management/commands/verify_flexpay_payments.py`

```python
from django.core.management.base import BaseCommand
from payments.flexpay_tasks import verify_pending_flexpay_payments
import logging

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Verify pending FlexPay payments with the gateway'

    def handle(self, *args, **options):
        try:
            updated_count = verify_pending_flexpay_payments()
            self.stdout.write(
                self.style.SUCCESS(f'Successfully verified {updated_count} payments')
            )
        except Exception as e:
            logger.error(f"Error running verify_flexpay_payments: {e}")
            self.stdout.write(
                self.style.ERROR(f'Error: {e}')
            )
```

### File: `core/management/commands/archive_important_data.py`

```python
from django.core.management.base import BaseCommand
from notifications.tasks import archive_important_data
import logging

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Archive important data for backup and compliance'

    def handle(self, *args, **options):
        try:
            archives = archive_important_data()
            self.stdout.write(
                self.style.SUCCESS(f'Successfully generated {len(archives)} archives')
            )
        except Exception as e:
            logger.error(f"Error running archive_important_data: {e}")
            self.stdout.write(
                self.style.ERROR(f'Error: {e}')
            )
```

## 4. Important Notes

### Flock Mechanism
- `/usr/bin/flock -n` is non-blocking
- If the lock is held, the command exits immediately with code 1
- This prevents duplicate processes on cPanel shared hosting
- Lock files are in `/tmp/` which is cleaned up periodically

### Database Connections
- Django-Q maintains database connections properly
- Each async task runs in a separate request context
- Database connections are pooled and reused

### Error Handling
- All tasks log to separate files in `logs/` directory
- Configure log rotation in your Django settings
- Monitor log files for errors

### Task Limits
- `timeout`: 90 seconds (shorter for cPanel stability)
- `retry`: 120 seconds (retry after 2 minutes if failed)
- `max_attempts`: 3 (retry up to 3 times)
- `queue_limit`: 50 (max pending tasks)

### Production Checklist
- [ ] Set `DEBUG=False` in production
- [ ] Update `SECRET_KEY` to a secure random value
- [ ] Configure `ALLOWED_HOSTS` with your domain
- [ ] Verify Redis is running and accessible
- [ ] Create logs directory with proper permissions
- [ ] Test each cron job manually before relying on schedule
- [ ] Monitor `/tmp/` for lock files
- [ ] Set up log rotation to prevent disk fill
- [ ] Test task failure handling and retries
- [ ] Monitor system resources (Redis memory, CPU)

### Monitoring

#### Check if qcluster is running:
```bash
# Via process list
ps aux | grep qcluster

# Via Redis
redis-cli
> KEYS django_q*
> GET django_q:wewa_platform:stats
```

#### Monitor logs:
```bash
# Follow qcluster log
tail -f /home/username/logs/qcluster.log

# Watch for errors
grep ERROR /home/username/logs/*.log
```

#### Test a task manually:
```bash
cd /home/username/project_path
/home/username/venv/bin/python manage.py shell

from django_q.tasks import async_task
from notifications.tasks import send_notification_async

# Test task
task_id = async_task('notifications.tasks.send_notification_async', 1, 'TEST', 'Test Title', 'Test Message')
print(f'Task {task_id} queued')
```

## 5. Troubleshooting

### Tasks not executing
1. Check qcluster is running: `ps aux | grep qcluster`
2. Check Redis: `redis-cli ping` should return `PONG`
3. Check logs: `tail /home/username/logs/qcluster.log`
4. Verify lock file: `ls /tmp/wewa_qcluster.lock`

### Memory usage spike
1. Check queue depth: `redis-cli LLEN django_q:wewa_platform:queue`
2. Reduce `queue_limit` in settings if queue keeps growing
3. Monitor task execution time in logs
4. Consider adjusting task scheduling frequency

### Redis connection issues
1. Test Redis: `redis-cli -h 127.0.0.1 -p 6379 ping`
2. Check password if configured
3. Verify Redis is listening: `netstat -an | grep 6379`
4. Check cPanel Redis availability

## 6. Future Migration Path

When ready to move from shared hosting to VPS:
- Replace cron jobs with systemd services
- Scale to multiple workers: `Q_CLUSTER.workers = 4`
- Consider Supervisor or systemd for process management
- No code changes needed - Django-Q configuration stays the same
