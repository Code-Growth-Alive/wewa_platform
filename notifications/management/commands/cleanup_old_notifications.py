from django.core.management.base import BaseCommand
from django.utils import timezone
from django.db.models import Q
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Cleanup old read notifications (older than 30 days). Run via cPanel cron.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--days',
            type=int,
            default=30,
            help='Delete notifications older than this many days (default: 30)',
        )

    def handle(self, *args, **options):
        try:
            days = options['days']
            cutoff_date = timezone.now() - timedelta(days=days)
            
            from notifications.models import Notification
            
            deleted_count, _ = Notification.objects.filter(
                is_read=True,
                read_at__lt=cutoff_date
            ).delete()
            
            self.stdout.write(
                self.style.SUCCESS(f'✓ Successfully cleaned up {deleted_count} old notifications (older than {days} days)')
            )
            logger.info(f"Cleanup: Deleted {deleted_count} old notifications")
            
        except Exception as e:
            logger.error(f"Error running cleanup_old_notifications: {e}", exc_info=True)
            self.stdout.write(
                self.style.ERROR(f'✗ Error: {e}')
            )
