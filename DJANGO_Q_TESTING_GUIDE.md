# Django-Q Setup & Testing Guide for cPanel

This guide covers testing and deploying the Django-Q async task system on cPanel shared hosting.

## Prerequisites

- Django 3.2+
- Django-Q installed and configured
- Redis running (typically localhost:6379 on cPanel)
- Python virtual environment activated

## Step 1: Verify Configuration

### 1.1 Check Settings
```bash
cd /home/destin/Projets/wewa_platform
source env/bin/activate
python manage.py shell
```

In the Python shell:
```python
from django.conf import settings

# Check Q_CLUSTER configuration
print(settings.Q_CLUSTER)

# Expected output should show:
# {
#   'name': 'wewa_platform',
#   'workers': 1,
#   'timeout': 90,
#   'retry': 120,
#   'queue_limit': 50,
#   'redis': {'host': '127.0.0.1', 'port': 6379, 'db': 0},
#   'max_attempts': 3,
#   'ack_failures': True,
#   'result_expires': 500,
# }

# Check CACHES configuration
print(settings.CACHES)

# Expected output should show separate Redis DB for caching:
# {
#   'default': {
#     'BACKEND': 'django_redis.cache.RedisCache',
#     'LOCATION': 'redis://127.0.0.1:6379/1',
#   }
# }

exit()
```

### 1.2 Verify Redis Connection
```bash
# Test Redis connectivity
redis-cli ping
# Should return: PONG

# Check Redis databases
redis-cli INFO keyspace
# Should show:
# db0:keys=... (Django-Q queue)
# db1:keys=... (Django cache)
```

### 1.3 Check Django-Q Installation
```bash
python manage.py qcluster --help
# Should display Django-Q cluster management options
```

## Step 2: Test Async Task Execution

### 2.1 Manual Task Test in Django Shell
```bash
python manage.py shell
```

```python
from django_q.tasks import async_task
import time

# Test 1: Simple async task
print("Test 1: Simple async task")
task_id = async_task('time.time')
print(f"Task ID: {task_id}")

# Test 2: Task with arguments
print("\nTest 2: Task with arguments")
task_id = async_task('builtins.print', 'Hello from Django-Q!')
print(f"Task ID: {task_id}")

# Test 3: Ride notification async task (actual app usage)
from rides.models import Ride
ride = Ride.objects.first()
if ride:
    task_id = async_task(
        'notifications.tasks.send_ride_notifications',
        ride.id,
        'requested',
        radius_meters=500
    )
    print(f"Ride notification task ID: {task_id}")

exit()
```

### 2.2 Start Django-Q Cluster
In a separate terminal:
```bash
cd /home/destin/Projets/wewa_platform
source env/bin/activate
python manage.py qcluster
```

Expected output:
```
03:14:23 [Q] INFO Worker-1 running.
03:14:23 [Q] INFO monitoring at 127.0.0.1:6379 db 0
03:14:23 [Q] INFO qcluster-1 started.
03:14:24 [Q] INFO Async task completed: task_id [result]
```

### 2.3 Check Execution Logs
```bash
# Monitor qcluster log in real-time
tail -f logs/qcluster.log

# Check for errors
grep ERROR logs/qcluster.log

# Count successful executions
grep -c "Async task completed" logs/qcluster.log
```

## Step 3: Test Management Commands

### 3.1 Test Cleanup Command
```bash
# Dry run (count without deleting)
python manage.py cleanup_old_notifications --days 30

# Actually run
python manage.py cleanup_old_notifications --days 30

# Expected output:
# ✓ Successfully cleaned up X old notifications (older than 30 days)
```

### 3.2 Test SOS Alert Check
```bash
# Check active SOS alerts
python manage.py check_active_sos_alerts --minutes 10

# Expected output (if no active alerts):
# ✓ No stale SOS alerts to remind about
```

### 3.3 Test Flexpay Verification
```bash
# Verify pending Flexpay payments
python manage.py verify_flexpay_payments

# Expected output:
# 🔄 Starting FlexPay payment verification...
# ✅ FlexPay verification completed successfully
```

### 3.4 Test Archive Command
```bash
# Dry run first (no changes)
python manage.py archive_important_data --days 90 --dry-run

# Expected output:
# 🔍 DRY RUN: Would archive X old ride(s) and Y old payment(s)

# Actually run
python manage.py archive_important_data --days 90

# Expected output:
# ✓ Successfully archived X ride(s) and Y payment(s)
```

## Step 4: Test Shell Script with Flock

### 4.1 Verify Script Executable
```bash
ls -l /home/destin/Projets/wewa_platform/run_qcluster.sh
# Should show: -rwxr-xr-x (executable)
```

### 4.2 Manual Script Execution
```bash
cd /home/destin/Projets/wewa_platform
./run_qcluster.sh

# Expected output:
# [2024-01-15 15:30:45] Starting qcluster process...
# [2024-01-15 15:30:47] qcluster started successfully (PID: 12345)
```

### 4.3 Test Flock Non-Blocking Behavior
```bash
# Run script multiple times rapidly - flock should prevent duplicates
for i in {1..5}; do
  ./run_qcluster.sh &
done
wait

# Check logs
tail -n 20 logs/qcluster_cron.log
# Should show only one process started, others skipped with "already running"
```

## Step 5: cPanel Cron Job Configuration

### 5.1 Access cPanel
1. Log in to cPanel (typically cpanel.yourdomain.com)
2. Go to **Advanced** → **Cron Jobs**

### 5.2 Create Cron Jobs

Create the following cron jobs:

#### 5.2.1 Django-Q Cluster (Every 5 minutes)
**Command:**
```
cd /home/destin/Projets/wewa_platform && ./run_qcluster.sh >> logs/qcluster_cron.log 2>&1
```

**Common Settings:**
- Minute: */5
- Hour: *
- Day: *
- Month: *
- Weekday: *

#### 5.2.2 Cleanup Old Notifications (Daily at 2 AM)
**Command:**
```
cd /home/destin/Projets/wewa_platform && source env/bin/activate && python manage.py cleanup_old_notifications --days 30 >> logs/cleanup_cron.log 2>&1
```

**Cron Settings:**
- Minute: 0
- Hour: 2
- Day: *
- Month: *
- Weekday: *

#### 5.2.3 Check SOS Alerts (Every 5 minutes)
**Command:**
```
cd /home/destin/Projets/wewa_platform && source env/bin/activate && python manage.py check_active_sos_alerts >> logs/sos_check_cron.log 2>&1
```

**Cron Settings:**
- Minute: */5
- Hour: *
- Day: *
- Month: *
- Weekday: *

#### 5.2.4 Verify Flexpay Payments (Every 30 minutes)
**Command:**
```
cd /home/destin/Projets/wewa_platform && source env/bin/activate && python manage.py verify_flexpay_payments >> logs/flexpay_cron.log 2>&1
```

**Cron Settings:**
- Minute: */30
- Hour: *
- Day: *
- Month: *
- Weekday: *

#### 5.2.5 Archive Data (Daily at 2:30 AM)
**Command:**
```
cd /home/destin/Projets/wewa_platform && source env/bin/activate && python manage.py archive_important_data --days 90 >> logs/archive_cron.log 2>&1
```

**Cron Settings:**
- Minute: 30
- Hour: 2
- Day: *
- Month: *
- Weekday: *

### 5.3 Verify Cron Job Creation
```bash
# SSH into server
crontab -l

# Should show all 5 cron jobs
# Verify logging (cPanel creates emails for each job run)
# Check cPanel's "Email Forwarders" or logs directory
```

## Step 6: Monitor & Debug

### 6.1 Real-Time Monitoring
```bash
# Watch qcluster log
watch -n 1 'tail -20 logs/qcluster.log'

# Watch all cron logs
tail -f logs/*_cron.log

# Monitor Redis queue
redis-cli
> INFO stats
> DBSIZE
> KEYS *
```

### 6.2 Check Active Processes
```bash
# List all qcluster processes
ps aux | grep "manage.py qcluster" | grep -v grep

# Count tasks in queue
python manage.py shell << EOF
from django_q.models import Task
print(f"Total tasks: {Task.objects.count()}")
print(f"Failed tasks: {Task.objects.filter(success=False).count()}")
print(f"Recent tasks:")
for task in Task.objects.order_by('-created')[:5]:
    print(f"  {task.id}: {task.func} - {'✓' if task.success else '✗'}")
EOF
```

### 6.3 Troubleshooting Common Issues

#### Issue: "Another qcluster process is already running"
**Solution:**
```bash
# Check if process is hung
ps aux | grep qcluster

# Force kill if necessary
pkill -f "manage.py qcluster"

# Remove stale lock file
rm -f /tmp/wewa_qcluster.lock

# Restart
./run_qcluster.sh
```

#### Issue: "Redis connection refused"
**Solution:**
```bash
# Verify Redis running
redis-cli ping

# Check Redis configuration in settings.py
grep -A 3 "redis" main/settings.py

# Verify env variables
cat .env | grep REDIS
```

#### Issue: "Task execution timeout"
**Solution:**
- Increase `timeout` in Q_CLUSTER (currently 90s)
- Break long-running tasks into smaller chunks
- Check for blocking operations in task code

#### Issue: "Database connection closed"
**Solution:**
```bash
# Add to run_qcluster.sh before qcluster start:
export DJANGO_SETTINGS_MODULE=main.settings

# Increase PostgreSQL/MySQL max connections if needed
# Check database logs: tail logs/qcluster.log | grep database
```

## Step 7: Production Checklist

- [ ] Redis is running and accessible (redis-cli ping)
- [ ] All environment variables set in .env (REDIS_HOST, REDIS_PORT, REDIS_PASSWORD)
- [ ] Django-Q settings in main/settings.py (Q_CLUSTER, CACHES)
- [ ] Logging configured and logs/ directory writable
- [ ] run_qcluster.sh is executable (chmod +x)
- [ ] All management commands run without errors
- [ ] Manual async_task tests complete successfully
- [ ] Cron jobs created in cPanel
- [ ] Log rotation configured (logrotate for logs/*.log)
- [ ] Error alerts configured (email or monitoring)
- [ ] Database backups scheduled
- [ ] Django-Q admin interface accessible (optional)

## Step 8: Optional - Django-Q Admin Interface

To monitor tasks in Django admin:

1. Add django_q to INSTALLED_APPS (already done)
2. Run migrations: `python manage.py migrate django_q`
3. Access admin: `/admin/django_q/`
4. Monitor:
   - Task list
   - Failures
   - Execution times
   - Queue status

## Step 9: Future Migration to VPS

When ready to migrate from cPanel to VPS:

1. Switch from cron jobs to systemd services
2. Use supervisor or systemd for process management
3. Enable multiple workers: `'workers': 4` in Q_CLUSTER
4. Increase timeout: `'timeout': 300` (5 minutes)
5. Use separate Redis instance
6. Enable Django-Q monitoring dashboard
7. Setup detailed alerting

## References

- [Django-Q Documentation](https://django-q.readthedocs.io/)
- [Redis Documentation](https://redis.io/documentation)
- [cPanel Cron Jobs](https://docs.cpanel.net/cpanel/advanced/cron-jobs/)
- [Linux Flock Manual](https://linux.die.net/man/1/flock)

## Support

For issues:
1. Check logs in `logs/` directory
2. Review Django-Q admin panel at `/admin/django_q/`
3. Check Redis connectivity: `redis-cli ping`
4. Verify database: `python manage.py dbshell`
5. Test individual management commands manually
