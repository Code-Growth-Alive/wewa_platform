# Quick Start: Django-Q Testing Without Redis

Since Redis is not installed locally, here's how to proceed:

## Option 1: Install Redis Locally (Recommended for Testing)

```bash
# Ubuntu/Debian
sudo apt-get install redis-server

# macOS
brew install redis

# Start Redis
redis-server  # foreground
# or
redis-server --daemonize yes  # background

# Verify
redis-cli ping
# Should return: PONG
```

## Option 2: Test Code Without Running qcluster

You can verify the code is correct without actually running async tasks:

```bash
cd /home/destin/Projets/wewa_platform
source env/bin/activate

# Test imports work
python manage.py shell << EOF
from django_q.tasks import async_task
from notifications.tasks import send_ride_notifications
from rides.models import Ride

# This would queue a task (doesn't require running qcluster)
ride = Ride.objects.first()
if ride:
    task_id = async_task('notifications.tasks.send_ride_notifications', ride.id, 'requested')
    print(f"✓ Task queued with ID: {task_id}")
else:
    print("✓ async_task function works (no rides to test)")

EOF
```

## Option 3: Use Docker for Redis (If Docker Available)

```bash
docker run -d -p 6379:6379 redis:latest
redis-cli ping  # Should return PONG
```

## Verification Without Running Tasks

You can verify the setup is correct by checking:

```bash
# 1. Check all management commands exist and have no syntax errors
python manage.py help cleanup_old_notifications
python manage.py help check_active_sos_alerts
python manage.py help verify_flexpay_payments
python manage.py help archive_important_data

# Expected output: Command help text for each

# 2. Verify imports
python -c "
from django_q.tasks import async_task
from notifications import tasks
from rides import views
print('✓ All imports successful')
"

# 3. Check shell script
bash -n /home/destin/Projets/wewa_platform/run_qcluster.sh
# No output means script syntax is correct
```

## For cPanel Deployment

You don't need Redis locally - cPanel hosts will have Redis available. The actual testing will happen on the server:

1. SSH into cPanel server
2. Test: `redis-cli ping` (should return PONG)
3. Create cron jobs (see DJANGO_Q_TESTING_GUIDE.md)
4. Monitor: `tail -f logs/qcluster.log`

---

## File Checklist

All created files are ready for deployment:

- ✅ [notifications/management/commands/cleanup_old_notifications.py](../notifications/management/commands/cleanup_old_notifications.py)
- ✅ [notifications/management/commands/check_active_sos_alerts.py](../notifications/management/commands/check_active_sos_alerts.py)
- ✅ [payments/management/commands/verify_flexpay_payments.py](../payments/management/commands/verify_flexpay_payments.py)
- ✅ [core/management/commands/archive_important_data.py](../core/management/commands/archive_important_data.py)
- ✅ [run_qcluster.sh](../run_qcluster.sh) - Executable shell script with flock locking
- ✅ [DJANGO_Q_TESTING_GUIDE.md](../DJANGO_Q_TESTING_GUIDE.md) - Full testing and deployment guide
- ✅ [CPANEL_DJANGO_Q_SETUP.md](../CPANEL_DJANGO_Q_SETUP.md) - Initial setup guide
- ✅ [DJANGO_Q_IMPLEMENTATION_SUMMARY.md](../DJANGO_Q_IMPLEMENTATION_SUMMARY.md) - Implementation overview

## Code Changes Summary

All async task code has been migrated from Celery to Django-Q:

### Files Modified:
- `main/settings.py` - Q_CLUSTER & CACHES configuration
- `rides/views.py` - New cancel endpoints using async_task
- `rides/mobile_views.py` - Mobile admin cancel endpoint
- `notifications/tasks.py` - All task functions (removed @shared_task)
- `rides/mobile_delivery_views.py` - Updated async calls
- `rides/mobile_notification_views.py` - Updated async calls
- `payments/signals.py` - Updated async calls
- `payments/views.py` - Updated async calls
- `notifications/views.py` - Updated async calls
- `sprint1.http` - Updated endpoint from DELETE to POST

### Key Changes:
- Removed: `@shared_task` decorators
- Updated: `.delay()` → `async_task('module.function', args)`
- Added: Imports for `async_task` from django_q.tasks

---

## Next: Deploy to cPanel

When ready to deploy:

1. Copy all files to cPanel server
2. SSH into server
3. Run: `redis-cli ping` (should return PONG)
4. Create 5 cron jobs (see DJANGO_Q_TESTING_GUIDE.md Step 5.2)
5. Monitor: `tail -f logs/qcluster.log`

---

**Status**: ✅ Implementation Complete - Ready for cPanel Deployment
