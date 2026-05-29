import os
from celery import Celery
from celery.schedules import crontab
from datetime import timedelta 

# Set default Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'main.settings')

app = Celery('wewa_platform')

# Load configuration from Django settings with 'CELERY_' prefix
app.config_from_object('django.conf:settings', namespace='CELERY')

# Auto-discover tasks from all registered apps
app.autodiscover_tasks()

# Celery Beat Schedule for periodic tasks
app.conf.beat_schedule = {
    'cleanup-old-notifications': {
        'task': 'notifications.tasks.cleanup_old_notifications',
        'schedule': crontab(hour=2, minute=0),  # Run daily at 2 AM
    },
    'check-active-sos-alerts': {
        'task': 'notifications.tasks.check_active_sos_alerts',
        'schedule': crontab(minute='*/5'),  # Run every 5 minutes
    },
    'archive-important-data-48h': {
        'task': 'notifications.tasks.archive_important_data',
        'schedule': timedelta(hours=48),
    },
}

@app.task(bind=True)
def debug_task(self):
    """Debug task for testing Celery"""
    print(f'Request: {self.request!r}')
