# Migration: Celery → Django-Q + cPanel Cron Jobs

## Overview
This document describes the migration from Celery/RabbitMQ to **Django-Q** with **cPanel Cron Jobs** for asynchronous task processing and scheduling.

## Why Django-Q + Cron?
- **Simpler infrastructure**: No need for separate Celery worker processes
- **cPanel compatible**: Uses Redis (built-in on cPanel) for task queuing
- **Easy scheduling**: cPanel cron jobs provide simple periodic task scheduling
- **Lower overhead**: Fewer processes to manage and monitor
- **Better for shared hosting**: No special requirements for background worker daemons

## Changes Made

### 1. Dependencies Updated

**Before:**
```
celery
django-celery-beat
flower
redis
```

**After:**
```
django-q
django-q[redis]
django-redis
redis
```

**Install new dependencies:**
```bash
pip install django-q[redis] django-redis
```

### 2. Settings Configuration

**Django-Q Configuration** (in `main/settings.py`):
```python
Q_CLUSTER = {
    'name': 'wewa_platform',
    'workers': 4,
    'timeout': 300,
    'retry': 360,
    'queue_limit': 50,
    'django_redis': 'default',
    'redis': REDIS_URL,
    'save_limit': 250,
    'orm': 'default',
    'catch_up': False,
    'max_attempts': 3,
    'log_level': 'INFO',
    'ack_failures': True,
    'task_attempt_count': 0,
    'bulk': 10,
    'result_expires': 500,
}

CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': REDIS_URL,
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        }
    }
}
```

### 3. Task Definition Changes

**Old Celery Task:**
```python
from celery import shared_task

@shared_task
def send_ride_notifications(ride_id, event_type):
    # task implementation
    pass

# Usage
send_ride_notifications.delay(ride_id=1, event_type='requested')
```

**New Django-Q Task:**
```python
from django_q.tasks import async_task, schedule

def send_ride_notifications(ride_id, event_type):
    # task implementation
    pass

# Usage (asynchronous)
async_task(send_ride_notifications, ride_id=1, event_type='requested')
```

## Migration Steps

### Step 1: Remove Celery Configuration
```bash
# Remove celery.py
rm main/celery.py

# Remove celery imports from wsgi.py and asgi.py
```

### Step 2: Update Task Files

Replace all `@shared_task` decorators with plain functions:

**File: `notifications/tasks.py`**
```python
# OLD
from celery import shared_task

@shared_task
def notify_all_admins(notification_type, title, message, **kwargs):
    # ...

# NEW
def notify_all_admins(notification_type, title, message, **kwargs):
    # ...
```

**File: `payments/flexpay_tasks.py`**
```python
# OLD
from celery import shared_task

@shared_task
def verify_pending_flexpay_payments():
    # ...

# NEW
def verify_pending_flexpay_payments():
    # ...
```

### Step 3: Update Task Invocations

**In view files (e.g., `rides/mobile_views.py`):**
```python
# OLD
from notifications.tasks import send_ride_notifications
send_ride_notifications.delay(ride.id, 'requested')

# NEW
from django_q.tasks import async_task
from notifications.tasks import send_ride_notifications
async_task(send_ride_notifications, ride.id, 'requested')
```

### Step 4: Setup cPanel Cron Jobs

For periodic tasks (like FlexPay verification), use cPanel cron jobs:

**Django-Q Management Command:**
```bash
python manage.py qcluster
```

**Or run tasks via Django management commands:**

Create management commands in each app:
```
rides/management/commands/verify_pending_tasks.py
payments/management/commands/verify_flexpay_payments.py
```

### Step 5: Configure cPanel Cron Jobs

**Access cPanel → Cron Jobs**

**Example 1: Verify FlexPay Payments (every 5 minutes)**
```
*/5 * * * * /path/to/env/bin/python /path/to/manage.py verify_flexpay_payments
```

**Example 2: Verify Pending FlexPay Every 10 Minutes**
```
*/10 * * * * /path/to/env/bin/python /path/to/manage.py verify_flexpay_payments >> /path/to/logs/flexpay_cron.log 2>&1
```

**Example 3: Cleanup Expired Payments Daily at 2 AM**
```
0 2 * * * /path/to/env/bin/python /path/to/manage.py cleanup_expired_payments >> /path/to/logs/cleanup_cron.log 2>&1
```

## Management Commands for Cron Jobs

### Create a management command for FlexPay verification:

**File: `payments/management/commands/verify_flexpay_payments.py`**
```python
from django.core.management.base import BaseCommand
from payments.flexpay_tasks import verify_pending_flexpay_payments
import logging

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Verify pending FlexPay payments'

    def handle(self, *args, **options):
        self.stdout.write('Starting FlexPay verification...')
        try:
            verify_pending_flexpay_payments()
            self.stdout.write(self.style.SUCCESS('FlexPay verification completed'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error: {str(e)}'))
            logger.error(f"FlexPay verification error: {str(e)}")
```

### Create a management command for cleanup:

**File: `payments/management/commands/cleanup_expired_payments.py`**
```python
from django.core.management.base import BaseCommand
from payments.flexpay_tasks import cleanup_expired_flespay_payments
import logging

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Cleanup expired FlexPay payments'

    def handle(self, *args, **options):
        self.stdout.write('Starting cleanup of expired payments...')
        try:
            cleanup_expired_flespay_payments()
            self.stdout.write(self.style.SUCCESS('Cleanup completed'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error: {str(e)}'))
            logger.error(f"Cleanup error: {str(e)}")
```

## Starting Django-Q

### Local Development:
```bash
# Start the Django-Q cluster (processes queued tasks)
python manage.py qcluster
```

### Production (cPanel):
Add to supervisor config or systemd service, or just rely on cron jobs for periodic tasks and use `qcluster` for immediate async tasks.

**Systemd service example: `/etc/systemd/system/wewa-djangoq.service`**
```ini
[Unit]
Description=WEWA Django-Q Task Queue
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/path/to/wewa_platform
ExecStart=/path/to/env/bin/python manage.py qcluster
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

## Monitoring

### Django-Q Admin Panel
Add to `urlpatterns` in `main/urls.py`:
```python
path('admin/django-q/', include('django_q.urls')),
```

Then access: `http://localhost:8000/admin/django-q/`

### View Queued Tasks
```bash
python manage.py qmonitor
```

## Error Handling

### Retry Logic
```python
from django_q.tasks import async_task

# With retry
async_task(
    send_ride_notifications,
    ride_id,
    'requested',
    retry=3,  # Retry up to 3 times
    timeout=300  # 5 minute timeout
)
```

### Exception Handling
```python
def send_ride_notifications(ride_id, event_type):
    try:
        # task logic
        pass
    except Exception as e:
        logger.error(f"Failed to send notification: {str(e)}")
        # Task will be retried automatically
        raise
```

## Testing Async Tasks

```python
from django_q.tasks import async_task
from django.test import TestCase
from notifications.tasks import send_ride_notifications

class RideNotificationTest(TestCase):
    def test_send_notification(self):
        # Queue the task
        task_id = async_task(
            send_ride_notifications,
            ride_id=1,
            event_type='requested'
        )
        
        # Verify task is queued
        self.assertIsNotNone(task_id)
```

## Troubleshooting

### Tasks not executing?
1. Ensure Redis is running: `redis-cli ping`
2. Check Django-Q cluster is running: `python manage.py qcluster`
3. Review logs: `logs/wewa_platform.log`

### High task failure rate?
1. Check `timeout` setting in `Q_CLUSTER`
2. Review task code for exceptions
3. Check Redis connectivity
4. Verify cron job permissions in cPanel

### Memory issues?
1. Reduce `workers` count in `Q_CLUSTER`
2. Lower `queue_limit`
3. Reduce `save_limit`

## Summary

| Aspect | Celery | Django-Q + Cron |
|--------|--------|-----------------|
| **Setup Complexity** | Complex | Simple |
| **Infrastructure** | Broker + Workers | Redis + Cron |
| **Async Tasks** | Celery workers | Django-Q cluster |
| **Scheduled Tasks** | Celery Beat | cPanel Cron |
| **Monitoring** | Flower | Django-Q Admin |
| **cPanel Friendly** | ❌ | ✅ |
| **Shared Hosting** | ❌ | ✅ |

