from django.core.management.base import BaseCommand
from django.utils import timezone
from django.db.models import Q
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Archive old important data (completed rides, payments). Run via cPanel cron once daily at 2 AM.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--days',
            type=int,
            default=90,
            help='Archive records older than this many days (default: 90)',
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be archived without actually doing it',
        )

    def handle(self, *args, **options):
        try:
            days = options['days']
            dry_run = options['dry_run']
            cutoff_date = timezone.now() - timedelta(days=days)
            
            from rides.models import Ride
            from payments.models import Payment
            
            # Count completed rides older than cutoff
            old_rides = Ride.objects.filter(
                status__in=['COMPLETED', 'CANCELLED'],
                updated_at__lt=cutoff_date
            )
            rides_count = old_rides.count()
            
            # Count completed payments older than cutoff
            old_payments = Payment.objects.filter(
                status='COMPLETED',
                updated_at__lt=cutoff_date
            )
            payments_count = old_payments.count()
            
            if dry_run:
                self.stdout.write(
                    self.style.WARNING(f'🔍 DRY RUN: Would archive {rides_count} old ride(s) and {payments_count} old payment(s)')
                )
                logger.info(f"Archive DRY RUN: {rides_count} rides, {payments_count} payments would be archived")
                return
            
            # Archive by setting a flag (soft delete)
            rides_archived = old_rides.update(is_archived=True)
            payments_archived = old_payments.update(is_archived=True)
            
            self.stdout.write(
                self.style.SUCCESS(f'✓ Successfully archived {rides_archived} ride(s) and {payments_archived} payment(s)')
            )
            logger.info(f"Archive: Archived {rides_archived} rides and {payments_archived} payments (older than {days} days)")
            
        except Exception as e:
            logger.error(f"Error running archive_important_data: {e}", exc_info=True)
            self.stdout.write(
                self.style.ERROR(f'✗ Error: {e}')
            )
