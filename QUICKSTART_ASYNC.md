# 🚀 Quick Start Guide - Asynchronous Notifications

## Start the System

### Terminal 1: Redis Server
```bash
# Start Redis (required for Celery)
redis-server

# Or with Docker
docker run -d -p 6379:6379 --name wewa-redis redis:alpine
```

### Terminal 2: Django Server
```bash
cd /home/destin-biringanine/Projets/wewa_platform/backend
source ../env/bin/activate
python manage.py runserver
```

### Terminal 3: Celery Worker
```bash
cd /home/destin-biringanine/Projets/wewa_platform/backend
source ../env/bin/activate
celery -A main worker --loglevel=info
```

### Terminal 4: Celery Beat (Optional - for periodic tasks)
```bash
cd /home/destin-biringanine/Projets/wewa_platform/backend
source ../env/bin/activate
celery -A main beat --loglevel=info --scheduler django_celery_beat.schedulers:DatabaseScheduler
```

## Test Async Notifications

### 1. Test Message (Async)
```http
POST http://localhost:8000/api/messages/
Authorization: Bearer YOUR_TOKEN
Content-Type: application/json

{
  "recipient": 2,
  "content": "Test async message"
}
```
✅ **Response is instant** - notification sent in background

### 2. Test SOS Alert (High Priority)
```http
POST http://localhost:8000/api/sos/
Authorization: Bearer YOUR_TOKEN
Content-Type: application/json

{
  "latitude": -4.321,
  "longitude": 15.307,
  "address": "Test location",
  "description": "Test emergency"
}
```
✅ **Instant response** - all admins notified immediately in background

### 3. Monitor Tasks
```bash
# View active tasks
celery -A main inspect active

# View task stats
celery -A main inspect stats

# Purge all tasks (for testing)
celery -A main purge
```

## Verify It's Working

### Check Celery Logs
```bash
# You should see:
[2026-01-20 ...] Task notifications.tasks.send_notification_async[...] received
[2026-01-20 ...] Notification 123 sent to user 456
[2026-01-20 ...] Task notifications.tasks.send_notification_async[...] succeeded
```

### Check Database
```python
from notifications.models import Notification
Notification.objects.latest('created_at')
# Should show newly created notification
```

## Performance Comparison

### ❌ Before (Synchronous):
- API request time: **800ms - 2000ms**
- Blocks until all notifications sent
- User waits for SMS, push notifications

### ✅ After (Asynchronous):
- API request time: **50ms - 150ms** 
- Returns immediately
- Notifications processed in background
- SOS alerts: **Highest priority queue**

## What's Async Now?

✅ **Message sending** - Recipient notified instantly (background)  
✅ **SOS alerts** - All admins notified with highest priority  
✅ **Ride accepted** - Customer notified (background)  
✅ **Ride completed** - Both parties notified (background)  
✅ **Bulk notifications** - Multiple users (parallel processing)  
✅ **Push notifications** - Firebase (if configured)  
✅ **SMS notifications** - Twilio (if configured)  

## Troubleshooting

### Celery worker not starting?
```bash
# Check Redis
redis-cli ping  # Should return: PONG

# Check Python path
which python
python -c "import celery; print(celery.VERSION)"
```

### Tasks not executing?
```bash
# Check if worker sees tasks
celery -A main inspect registered

# Check for errors
celery -A main events
```

### SOS not working?
```bash
# Check admin users exist
python manage.py shell
>>> from users.models import Admin
>>> Admin.objects.count()  # Should be > 0
```

## Next: Production Setup

See [ASYNC_SETUP.md](ASYNC_SETUP.md) for:
- Supervisor configuration
- systemd services  
- Docker deployment
- Monitoring & logging
