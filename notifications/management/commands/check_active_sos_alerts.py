from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from django_q.tasks import async_task
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Check for SOS alerts that have been active too long. Run via cPanel cron every 5 minutes.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--minutes',
            type=int,
            default=10,
            help='Trigger reminder for SOS alerts active longer than this many minutes (default: 10)',
        )

    def handle(self, *args, **options):
        try:
            minutes = options['minutes']
            cutoff_time = timezone.now() - timedelta(minutes=minutes)
            
            from notifications.models import SOS, Notification
            from users.models import Admin
            
            # Find SOS alerts active for more than X minutes
            stale_alerts = SOS.objects.filter(
                status='ACTIVE',
                triggered_at__lt=cutoff_time
            ).select_related('user', 'location')
            
            if stale_alerts.exists():
                self.stdout.write(self.style.WARNING(f'⚠️  Found {stale_alerts.count()} stale SOS alert(s)'))
                
                # Send reminder to admins
                admins = Admin.objects.select_related('user').all()
                notifications_created = 0
                
                for alert in stale_alerts:
                    for admin in admins:
                        # Use async_task for non-blocking notifications
                        async_task(
                            'notifications.tasks.send_notification_async',
                            admin.user.id,
                            'SOS',
                            '⚠️ SOS Non Résolue',
                            f'L\'alerte SOS de {alert.user.email} est toujours active depuis {alert.triggered_at.strftime("%H:%M:%S")}. '
                            f'Localisation: {alert.location.address}'
                        )
                        notifications_created += 1
                
                self.stdout.write(
                    self.style.SUCCESS(f'✓ Sent {notifications_created} reminder notification(s) for {stale_alerts.count()} SOS alert(s)')
                )
                logger.warning(f"SOS Check: {stale_alerts.count()} stale alerts found, {notifications_created} reminders sent")
            else:
                self.stdout.write(self.style.SUCCESS('✓ No stale SOS alerts to remind about'))
                logger.debug("SOS Check: No stale alerts")
            
        except Exception as e:
            logger.error(f"Error running check_active_sos_alerts: {e}", exc_info=True)
            self.stdout.write(
                self.style.ERROR(f'✗ Error: {e}')
            )
