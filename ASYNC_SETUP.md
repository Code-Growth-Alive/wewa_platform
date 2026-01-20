# Wewa Platform - Asynchronous Task Processing

This document explains how to run the asynchronous notification and SOS alert system.

## Prerequisites

- Redis server running on localhost:6379
- Celery installed (included in requirements.txt)

## Starting the Services

### 1. Start Redis Server

```bash
# On Ubuntu/Debian
sudo service redis-server start

# Or with Docker
docker run -d -p 6379:6379 redis:alpine

# Check if Redis is running
redis-cli ping
# Should return: PONG
```

### 2. Start Django Development Server

```bash
cd backend
python manage.py runserver
```

### 3. Start Celery Worker (in a new terminal)

```bash
cd backend
./start_celery_worker.sh

# Or manually:
celery -A main worker --loglevel=info
```

### 4. Start Celery Beat (in another terminal) - Optional

For periodic tasks like cleanup and SOS alert monitoring:

```bash
cd backend
./start_celery_beat.sh

# Or manually:
celery -A main beat --loglevel=info --scheduler django_celery_beat.schedulers:DatabaseScheduler
```

## Async Features

### 📱 Instant Notifications

All notifications are sent asynchronously without blocking the API response:

- **Ride Accepted**: Customer notified instantly when driver accepts
- **Ride Completed**: Both parties notified with payment info
- **New Messages**: Recipients notified immediately
- **Rating Received**: Users notified when rated

### 🚨 SOS Alerts (CRITICAL)

SOS alerts are processed with **HIGHEST PRIORITY**:

1. User triggers SOS via API
2. API responds immediately (non-blocking)
3. Celery dispatches alert to ALL admins instantly
4. Push notifications sent (if configured)
5. SMS sent to admins (if configured)
6. Periodic checks for unresolved alerts every 5 minutes

### 📊 Periodic Tasks

- **Cleanup Old Notifications**: Daily at 2 AM
- **Check Active SOS Alerts**: Every 5 minutes (sends reminders if active > 10 min)

## Configuration

Add to your `.env` file:

```env
# Celery/Redis
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# Optional: SMS via Twilio
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=+1234567890

# Optional: Push Notifications via Firebase
FIREBASE_CREDENTIALS_PATH=/path/to/firebase-credentials.json
```

## Testing Async Tasks

### Test Notification
```python
from notifications.tasks import send_notification_async

# Send test notification
send_notification_async.delay(
    user_id=1,
    notification_type='SYSTEM',
    title='Test',
    message='This is a test notification'
)
```

### Test SOS Alert
```python
from notifications.tasks import trigger_sos_alert_async

# Trigger test SOS
trigger_sos_alert_async.delay(sos_id=1)
```

### Monitor Tasks
```bash
# View active tasks
celery -A main inspect active

# View registered tasks
celery -A main inspect registered

# Check task stats
celery -A main inspect stats
```

## Production Deployment

For production, use a process manager like Supervisor or systemd:

### Supervisor Configuration (`/etc/supervisor/conf.d/wewa-celery.conf`)

```ini
[program:wewa-celery-worker]
command=/path/to/venv/bin/celery -A main worker --loglevel=info
directory=/path/to/backend
user=www-data
autostart=true
autorestart=true
stdout_logfile=/var/log/celery/worker.log
stderr_logfile=/var/log/celery/worker_error.log

[program:wewa-celery-beat]
command=/path/to/venv/bin/celery -A main beat --loglevel=info --scheduler django_celery_beat.schedulers:DatabaseScheduler
directory=/path/to/backend
user=www-data
autostart=true
autorestart=true
stdout_logfile=/var/log/celery/beat.log
stderr_logfile=/var/log/celery/beat_error.log
```

Then:
```bash
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start wewa-celery-worker wewa-celery-beat
```

## Troubleshooting

### Celery worker not starting
- Check Redis is running: `redis-cli ping`
- Check firewall: `telnet localhost 6379`
- View logs in `logs/celery_worker.log`

### Tasks not executing
- Check Celery worker is running
- Check task registration: `celery -A main inspect registered`
- Check task queue: `celery -A main inspect active`

### SOS alerts not working
- Verify admin users exist in database
- Check Celery logs for errors
- Test manually: `trigger_sos_alert_async.delay(sos_id)`

## API Usage

### Trigger SOS (Returns immediately)
```http
POST /api/sos/
Authorization: Bearer {token}
Content-Type: application/json

{
  "latitude": -4.321,
  "longitude": 15.307,
  "address": "Avenue de la Liberation",
  "description": "Emergency situation",
  "ride": 123
}
```

Response (instant, non-blocking):
```json
{
  "id": 1,
  "alert_status": "dispatched",
  "message": "Alerte SOS envoyée. Les administrateurs sont notifiés immédiatement."
}
```

All admin notifications are sent asynchronously in the background.
